/* Google Analytics: paste your Measurement ID between the quotes, e.g. "G-ABC123XYZ". Nothing loads while it is empty. */
const GA_ID = "";
if (GA_ID) {
  const s = document.createElement('script');
  s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID; document.head.append(s);
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { dataLayer.push(arguments); };
  gtag('js', new Date()); gtag('config', GA_ID);
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="tel:"], a[href^="mailto:"]');
    if (a) gtag('event', a.href.startsWith('tel:') ? 'phone_click' : 'email_click');
  });
}
