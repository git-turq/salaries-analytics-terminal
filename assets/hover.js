// Hover grow for the Salaries Analytics Terminal map. See TWEAKS_v0.0.2 Change C.
// Adds class "near" to the ONE clickable node closest to the cursor, if the cursor is
// on it or within NEAR_PX screen pixels of its edge. styles.py makes ".near" nodes ~10% bigger.
(function () {
  var NEAR_PX = 18;
  var CLICKABLE = { group: true, magnifier: true, ghost: true };  // team/child clicks do nothing

  function findCy() {  // same lookup as float.js
    var root = document.getElementById("flow-map");
    if (!root) return null;
    var all = [root].concat(Array.prototype.slice.call(root.querySelectorAll("div")));
    for (var i = 0; i < all.length; i++) {
      if (all[i]._cyreg && all[i]._cyreg.cy) return all[i]._cyreg.cy;
    }
    return null;
  }

  function clearNear(cy) {
    cy.nodes(".near").removeClass("near");
    cy.container().style.cursor = "";
  }

  function onMove(evt) {
    try {
      var cy = evt.cy, p = evt.position;          // p is in map coordinates
      var pad = NEAR_PX / cy.zoom();               // convert screen px to map units
      var best = null, bestD = Infinity;
      cy.nodes().forEach(function (n) {
        if (!CLICKABLE[n.data("kind")]) return;
        var b = n.boundingBox({ includeLabels: false });
        var dx = Math.max(b.x1 - p.x, 0, p.x - b.x2);
        var dy = Math.max(b.y1 - p.y, 0, p.y - b.y2);
        var d = Math.sqrt(dx * dx + dy * dy);      // 0 when the cursor is on the node
        if (d <= pad && d < bestD) { best = n; bestD = d; }
      });
      cy.nodes(".near").not(best || cy.collection()).removeClass("near");
      if (best) { best.addClass("near"); cy.container().style.cursor = "pointer"; }
      else { cy.container().style.cursor = ""; }
    } catch (e) { /* hover must never break the page */ }
  }

  // Attach once per Cytoscape instance; re-check because Dash can re-create it.
  setInterval(function () {
    try {
      var cy = findCy();
      if (!cy || cy.scratch("_hoverBound")) return;
      cy.scratch("_hoverBound", true);
      cy.on("mousemove", onMove);
      cy.on("mouseout", function (e) { if (e.target === cy) clearNear(cy); });
    } catch (e) {}
  }, 500);
})();