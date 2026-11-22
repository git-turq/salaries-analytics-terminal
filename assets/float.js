// Gentle node drift for the Salaries Analytics Terminal map. See SPEC §13.
(function () {
  function findCy() {
    var root = document.getElementById("flow-map");
    if (!root) return null;
    var all = [root].concat(Array.prototype.slice.call(root.querySelectorAll("div")));
    for (var i = 0; i < all.length; i++) {
      if (all[i]._cyreg && all[i]._cyreg.cy) return all[i]._cyreg.cy;
    }
    return null;
  }

  function tick() {
    try {
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      var cy = findCy();
      if (!cy) return;
      cy.nodes().forEach(function (node) {
        try {
          var hx = node.data("hx");
          if (hx === undefined || hx === null) return;
          if (node.animated() || node.hasClass("near")) return;
          var hy = node.data("hy");
          var dx = node.position("x") - hx;
          var dy = node.position("y") - hy;
          if (dx * dx + dy * dy > 400) {
            node.stop(true);
            node.position({ x: hx, y: hy });
          }
          var range = node.data("kind") === "team" ? 3 : 6;
          var tx = hx + (Math.random() * 2 - 1) * range;
          var ty = hy + (Math.random() * 2 - 1) * range;
          var dur = 2500 + Math.floor(Math.random() * 2001);
          node.animate(
            { position: { x: tx, y: ty } },
            { duration: dur, easing: "ease-in-out-sine", queue: false }
          );
        } catch (e) {
          // per-node error must not break other nodes
        }
      });
    } catch (e) {
      // tick-level catch: float must never break the page
    }
  }

  setInterval(tick, 300);
})();