"""nbte.iap2: link framing, control messages, and route guidance decoded into nav hints."""
import struct
import unittest

from nbte import iap2, kilist, nav


def update(index, distance, unit=2, state=1):
    return iap2.control_message(iap2.ROUTE_GUIDANCE_UPDATE, [
        (iap2.ROUTE_STATE, bytes([state])), (iap2.MANEUVER_LIST, struct.pack(">H", index)),
        (iap2.DISTANCE_TO_MANEUVER_TEXT, distance.encode() + b"\x00"),
        (iap2.DISTANCE_TO_MANEUVER_UNIT, bytes([unit]))])


def maneuver(index, maneuver_type, exit_angle=None):
    parameters = [(iap2.MANEUVER_INDEX, struct.pack(">H", index)), (iap2.MANEUVER_TYPE, bytes([maneuver_type]))]
    if exit_angle is not None:
        parameters.append((iap2.EXIT_ANGLE, struct.pack(">h", exit_angle)))
    return iap2.control_message(iap2.MANEUVER_UPDATE, parameters)


class FramingTest(unittest.TestCase):
    def test_control_message_round_trip(self):
        message = iap2.control_message(0x5201, [(1, b"\x01"), (11, b"150\x00")])
        self.assertEqual(iap2.parse_control(message), (0x5201, [(1, b"\x01"), (11, b"150\x00")]))

    def test_packet_bytes_sum_to_zero(self):
        packet = iap2.link_packet(b"\x40\x40\x00\x06\x52\x00", sequence=7, acknowledge=3)
        self.assertEqual(sum(packet[:9]) & 0xFF, 0)
        self.assertEqual(sum(packet[9:]) & 0xFF, 0)
        self.assertEqual(struct.unpack_from(">H", packet, 2)[0], len(packet))

    def test_a_parameter_running_past_the_end_is_refused(self):
        with self.assertRaises(ValueError):
            iap2.parse_parameters(struct.pack(">HH", 40, 1) + b"ab")

    def test_reader_joins_pieces_and_skips_damage(self):
        first, second = (iap2.link_packet(update(0, text), sequence) for sequence, text in enumerate(("300", "150")))
        damaged = bytearray(iap2.link_packet(update(0, "999"), 9))
        damaged[-3] ^= 0x10
        stream = b"\x00junk" + first + bytes(damaged) + second
        reader, packets = iap2.LinkReader(), []
        for at in range(0, len(stream), 5):
            packets += reader.feed(stream[at:at + 5])
        self.assertEqual([packet[1] for packet in packets], [0, 1])

    def test_an_acknowledge_without_payload_is_a_packet(self):
        packets = iap2.LinkReader().feed(iap2.link_packet(b"", sequence=4, acknowledge=2))
        self.assertEqual(packets, [(0x40, 4, 2, 1, b"")])


class ArrowTest(unittest.TestCase):
    def test_fixed_types(self):
        self.assertEqual([iap2.arrow_of(kind) for kind in (1, 2, 49, 50, 4, 51)],
                         ["left", "right", "slight_left", "slight_right", "uturn", "straight"])

    def test_other_types_go_by_the_exit_angle(self):
        turns = {0: "straight", 30: "slight_right", -30: "slight_left", 90: "right", -90: "left", 130: "sharp_right",
                 -130: "sharp_left", 170: "uturn", -175: "uturn"}
        self.assertEqual({degrees: iap2.arrow_of(28, degrees) for degrees in turns}, turns)
        self.assertEqual(iap2.arrow_of(28), "straight")

    def test_ramps_and_u_turns_follow_the_traffic_side(self):
        self.assertEqual([iap2.arrow_of(8, None, left) for left in (False, True)], ["exit_right", "exit_left"])
        self.assertEqual([iap2.arrow_of(4, None, left) for left in (False, True)], ["uturn", "uturn_right"])

    def test_every_arrow_exists_in_nav(self):
        arrows = set(iap2.ARROW_OF_TYPE.values()) | {iap2.arrow_of(28, d) for d in range(-180, 181, 5)}
        self.assertLessEqual(arrows, set(nav.ARROWS))


class GuidanceTest(unittest.TestCase):
    def feed(self, session, *messages, start=0):
        return session.feed(b"".join(iap2.link_packet(m, start + i) for i, m in enumerate(messages)))

    def test_no_hint_until_the_current_maneuver_is_known(self):
        session = iap2.Session()
        self.assertEqual(self.feed(session, update(0, "300")), [])
        self.assertEqual(self.feed(session, maneuver(0, 2), start=1), [("right", "300", "m")])

    def test_distance_and_maneuver_changes_give_new_hints(self):
        session = iap2.Session()
        hints = self.feed(session, maneuver(0, 2), maneuver(1, 28, -90), update(0, "300"), update(0, "150"),
                          update(0, "150"), update(1, "1.2", unit=0))
        self.assertEqual(hints, [("right", "300", "m"), ("right", "150", "m"), ("left", "1.2", "km")])

    def test_an_empty_maneuver_list_hides_the_hint(self):
        session = iap2.Session()
        ended = iap2.control_message(iap2.ROUTE_GUIDANCE_UPDATE, [(iap2.ROUTE_STATE, b"\x00"),
                                                                  (iap2.MANEUVER_LIST, b"")])
        self.assertEqual(self.feed(session, maneuver(0, 1), update(0, "80"), ended), [("left", "80", "m"), None])

    def test_a_link_restart_forgets_the_route(self):
        session = iap2.Session()
        self.feed(session, maneuver(0, 1), update(0, "80"))
        self.assertEqual(session.feed(iap2.link_packet(b"\x01\x00", 0, control=0x80)), [None])
        self.assertEqual(self.feed(session, update(0, "70"), start=1), [])

    def test_other_and_broken_messages_change_nothing(self):
        session = iap2.Session()
        broken = iap2.control_message(iap2.ROUTE_GUIDANCE_UPDATE, [(1, b"\x01")])[:-1] + b"\xff\xff\xff"
        other = iap2.control_message(0x4E09, [(0, b"x")])
        self.assertEqual(self.feed(session, maneuver(0, 1), update(0, "80"), other, broken), [("left", "80", "m")])

    def test_demo_drive_decodes_to_the_nav_demo_route(self):
        hints = iap2.Session().feed(iap2.demo_stream())
        self.assertEqual(hints, [tuple(step) for step in nav.DEMO_ROUTE])
        for hint in hints:
            self.assertTrue(nav.show_messages(*hint))


class NowPlayingTest(unittest.TestCase):
    def play(self, *messages):
        playing = iap2.NowPlaying()
        for message in messages:
            self.assertTrue(playing.apply(*iap2.parse_control(message)))
        return playing

    def test_nothing_is_shown_without_a_title(self):
        self.assertIsNone(self.play(iap2.now_playing_message(queue_index=2, queue_count=9, status=iap2.PLAYING)).track())

    def test_first_track_has_no_neighbours(self):
        track = self.play(iap2.now_playing_message("One", "Band", 4, 9, iap2.PLAYING)).track()
        self.assertEqual(track, kilist.Track("One", "Band", 4, 9))

    def test_played_titles_become_neighbours(self):
        message = iap2.now_playing_message
        playing = self.play(message("One", "A", 0, 3), message("Two", "B", 1, 3), message("Three", "C", 2, 3),
                            message("Two", "B", 1, 3))
        self.assertEqual(playing.track(), kilist.Track("Two", "B", 1, 3, "One", "Three"))

    def test_updates_are_deltas(self):
        playing = self.play(iap2.now_playing_message("One", "Band", 0, 3, iap2.PLAYING),
                            iap2.now_playing_message(status=iap2.PAUSED))
        self.assertEqual(playing.track(), kilist.Track("One", "Band", 0, 3))
        playing.apply(*iap2.parse_control(iap2.now_playing_message(status=iap2.STOPPED)))
        self.assertIsNone(playing.track())

    def test_title_and_index_from_different_messages_are_never_paired(self):
        message = iap2.now_playing_message
        playing = self.play(message("One", "A", 0, 3), message(queue_index=1), message("Two", "B"))
        self.assertEqual(playing.titles, {0: "One"})
        self.assertEqual(playing.track(), kilist.Track("Two", "B", 1, 3))       # no neighbours: its place is unsure
        playing = self.play(message("One", "A", 0, 3), message("Two", "B"), message(queue_index=1))
        self.assertEqual(playing.track(), kilist.Track("Two", "B", 1, 3))

    def test_new_queue_length_forgets_the_titles(self):
        message = iap2.now_playing_message
        playing = self.play(message("One", "A", 0, 3), message("Other", "B", 1, 7))
        self.assertEqual(playing.track(), kilist.Track("Other", "B", 1, 7))

    def test_session_takes_both_kinds_and_forgets_on_link_synchronisation(self):
        session = iap2.Session()
        session.feed(iap2.link_packet(iap2.now_playing_message("One", "A", 0, 3), 0)
                     + iap2.link_packet(maneuver(0, 1), 1))
        self.assertEqual(session.playing.title, "One")
        self.assertEqual(session.guidance.maneuvers[0].type, 1)
        session.feed(iap2.link_packet(b"", 0, control=iap2.SYN))
        self.assertIsNone(session.playing.track())

    def test_demo_queue(self):
        session = iap2.Session()
        session.feed(iap2.demo_media_stream()[:-len(iap2.link_packet(iap2.now_playing_message(status=0), 5))])
        self.assertEqual(session.playing.track(),
                         kilist.Track("Around the World", "Daft Punk", 3, 4, "Enjoy the Silence"))


if __name__ == "__main__":
    unittest.main()
