// Editor canvas only: give core/button links the same dga-btn classes the front end gets from
// functions.php (render_block_core/button), so the editor uses dga.css unchanged.
(function () {
  var apply = function () {
    document.querySelectorAll('.wp-block-button').forEach(function (block) {
      var link = block.querySelector('.wp-block-button__link');
      if (!link) return;
      var m = block.className.match(/is-style-dga-([a-z-]+)/);
      var variant = m ? m[1] : (/is-style-outline/.test(block.className) ? 'secondary-outline' : 'primary');
      Array.prototype.slice.call(link.classList).forEach(function (c) {
        if (c.indexOf('dga-btn--') === 0 && c !== 'dga-btn--' + variant) link.classList.remove(c);
      });
      if (!link.classList.contains('dga-btn')) link.classList.add('dga-btn');
      if (variant !== 'primary' && !link.classList.contains('dga-btn--' + variant)) link.classList.add('dga-btn--' + variant);
    });
  };
  new MutationObserver(apply).observe(document.documentElement, { subtree: true, childList: true, attributes: true, attributeFilter: ['class'] });
  apply();
})();
