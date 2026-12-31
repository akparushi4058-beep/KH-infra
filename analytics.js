// Shared by the catalogue, product pages and delivery pages.
(() => {
  if (window.khTrackProduct || typeof gtag !== 'function') return;
  let pageProduct;
  const schema = document.querySelector('script[type="application/ld+json"]');
  if (schema) {
    try {
      const item = JSON.parse(schema.textContent);
      if (item['@type'] === 'Product') pageProduct = item.name;
    } catch { /* Keep contact tracking available even without valid metadata. */ }
  }
  function track(event, product) {
    const params = {page_location: location.origin + location.pathname};
    if (product) params.product_name = product;
    gtag('event', event, params);
  }
  window.khTrackProduct = name => track('product_view', name);
  if (pageProduct) window.khTrackProduct(pageProduct);
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href]');
    if (!a) return;
    let event;
    if (a.protocol === 'tel:') event = 'phone_click';
    else if (a.protocol === 'mailto:') event = 'email_click';
    else if (['wa.me', 'api.whatsapp.com'].includes(a.hostname)) event = 'whatsapp_click';
    else if (a.hostname === 'maps.app.goo.gl' || a.hostname === 'maps.google.com' ||
      (a.hostname === 'www.google.com' && a.pathname.startsWith('/maps'))) event = 'directions_click';
    else if (/\.pdf$/i.test(a.pathname)) event = 'brochure_click';
    if (!event) return;
    const modal = document.querySelector('[aria-hidden="false"] #mName');
    track(event, modal ? modal.textContent.trim() : pageProduct);
  }, true);
})();
