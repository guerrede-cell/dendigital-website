/* Google Tag Manager. Analytics (GA4) and any other tags are managed inside this container at tagmanager.google.com. */
const GTM_ID = "GTM-MD9LWBCZ";
window.dataLayer = window.dataLayer || [];
if (GTM_ID && /(^|\.)dendigital\.co$/.test(location.hostname)) {   /* live site only, so previews don't count as visits */
  dataLayer.push({ 'gtm.start': Date.now(), event: 'gtm.js' });
  const s = document.createElement('script');
  s.async = true; s.src = 'https://www.googletagmanager.com/gtm.js?id=' + GTM_ID; document.head.append(s);
}
/* Events to use as triggers in Tag Manager: phone_click, email_click */
document.addEventListener('click', e => {
  const a = e.target.closest('a[href^="tel:"], a[href^="mailto:"]');
  if (a) dataLayer.push({ event: a.href.startsWith('tel:') ? 'phone_click' : 'email_click' });
});
