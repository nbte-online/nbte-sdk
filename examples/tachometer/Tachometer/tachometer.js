/* tachometer.js - a round tachometer with the gear, the speed beside it and a button that puts both on the cluster.
 * The scale is drawn once; each new value draws the picture of the scale and the arc over it, which is cheap enough for
 * the head unit's processor.
 */
(function () {
    'use strict';

    var TOP = 7000, RED = 6000;                     /* rpm */
    var START = 0.75 * Math.PI, SWEEP = 1.5 * Math.PI;
    var canvas = document.getElementById('dial'), pen = canvas.getContext('2d');
    var scale = document.createElement('canvas');
    var size = 0, shown = null, onCluster = false, sent = '';

    function byId(id) { return document.getElementById(id); }

    function angle(rpm) { return START + SWEEP * Math.min(rpm, TOP) / TOP; }

    function arc(to, from, until, color, width) {
        to.beginPath();
        to.strokeStyle = color;
        to.lineWidth = width;
        to.arc(size / 2, size / 2, size * 0.43, angle(from), angle(until));
        to.stroke();
    }

    function drawScale() {
        var to = scale.getContext('2d'), rpm, a;
        size = Math.min(window.innerHeight, Math.floor(window.innerWidth / 2)) - 16;
        canvas.width = canvas.height = scale.width = scale.height = size;
        arc(to, 0, TOP, '#2a2a2a', size * 0.08);
        arc(to, RED, TOP, '#7a1a1a', size * 0.08);
        to.fillStyle = '#ccc';
        to.font = Math.round(size * 0.065) + 'px sans-serif';
        to.textAlign = 'center';
        to.textBaseline = 'middle';
        for (rpm = 0; rpm <= TOP; rpm += 1000) {
            a = angle(rpm);
            to.fillText(rpm / 1000, size / 2 + Math.cos(a) * size * 0.33, size / 2 + Math.sin(a) * size * 0.33);
        }
    }

    function draw(rpm, gear) {
        pen.clearRect(0, 0, size, size);
        pen.drawImage(scale, 0, 0);
        if (rpm) arc(pen, 0, rpm, rpm < RED ? '#ff9d00' : '#ff3020', size * 0.08);
        pen.fillStyle = '#fff';
        pen.textAlign = 'center';
        pen.textBaseline = 'middle';
        pen.font = 'bold ' + Math.round(size * 0.2) + 'px sans-serif';
        pen.fillText(gear || '--', size / 2, size * 0.47);
        pen.font = Math.round(size * 0.08) + 'px sans-serif';
        pen.fillText(rpm === null ? '-- rpm' : rpm + ' rpm', size / 2, size * 0.64);
    }

    function toCluster(car) {
        var rows = [car.speed + ' km/h', 'Gear ' + (car.gear || '--')], text = rows.join();
        if (text === sent) return;                  /* the cluster gets a change, not four copies a second */
        sent = text;
        nbte.cluster.show('Tachometer', rows);
    }

    drawScale();
    draw(null, null);
    window.addEventListener('resize', function () { drawScale(); shown = null; });

    nbte.car.watch(function (car) {
        var now = car ? [car.rpm, car.gear, car.speed].join() : 'none';
        if (now === shown) return;
        shown = now;
        draw(car && car.rpm, car && car.gear);
        byId('speed').textContent = car && car.speed !== null ? car.speed : '--';
        byId('fuel').textContent = car && car.range !== null ? 'Range ' + car.range + ' km' : '';
        if (car && onCluster) toCluster(car);
    });

    byId('cluster').addEventListener('click', function () {
        onCluster = !onCluster;
        sent = '';
        byId('cluster').textContent = onCluster ? 'Remove from the cluster' : 'Show on the cluster';
        if (!onCluster) nbte.cluster.hide();
        else if (nbte.car.last()) toCluster(nbte.car.last());
    });
}());
