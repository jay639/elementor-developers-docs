(function(){
  var c=window.SITE||{},keys=['gclid','gbraid','wbraid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'];
  var q=new URLSearchParams(location.search),s={};
  try{s=JSON.parse(sessionStorage.getItem('ad')||'{}')}catch(e){}
  keys.forEach(function(k){if(q.get(k))s[k]=q.get(k)});
  try{sessionStorage.setItem('ad',JSON.stringify(s))}catch(e){}
  document.querySelectorAll('form[data-lead]').forEach(function(f){
    keys.concat('page').forEach(function(k){
      var i=document.createElement('input');i.type='hidden';i.name=k;
      i.value=k==='page'?location.pathname:(s[k]||'');f.appendChild(i);
    });
    var d=f.querySelector('input[type=date]');
    if(d){var n=new Date();n.setMinutes(n.getMinutes()-n.getTimezoneOffset());d.min=n.toISOString().slice(0,10)}
  });
  function conv(label,name){
    window.dataLayer=window.dataLayer||[];dataLayer.push({event:name});
    if(window.gtag&&c.ads&&label)gtag('event','conversion',{send_to:c.ads+'/'+label});
  }
  document.addEventListener('click',function(e){
    var a=e.target.closest('a[href]');if(!a)return;
    if(a.href.indexOf('tel:')===0)conv(c.call,'call_click');
    if(a.href.indexOf('https://wa.me/')===0)conv(c.wa,'whatsapp_click');
  });
  // fires once, only after the server accepted an enquiry
  if(document.body.dataset.thanks&&q.get('ok')==='1'){conv(c.lead,'generate_lead');history.replaceState(null,'',location.pathname)}
})();
