// Đổi hình nền trang chọn báo và bìa báo. Lựa chọn được nhớ trên máy từng người.
(function(){
  var S=document.currentScript.src.replace(/[^\/]*$/,''),H=document.documentElement,K='diemtin-tuychinh';
  var DS=[['1','Cờ và sen','goc-co'],['2','Vui tươi','nen-2'],['3','Lá màu nhạt','nen-3'],['4','Nón lá','goc-non-la'],['5','Cánh sen','nen-5'],['6','Đồng cỏ','nen-6']];
  function doc(){try{return JSON.parse(localStorage.getItem(K))||{}}catch(e){return {}}}
  function u(f){return 'url('+S+f+'.webp)'}
  var css='',P=':is(h2,.cu,.note,.cover ol,.cover ul)';
  ['2','3','4','5','6'].forEach(function(n){
    var h='html[data-anh="'+n+'"]:not(.toi) ';
    css+=h+'body.chon{background:#fbf9f4}'+h+'body.chon:after,'+h+'.cover:before,'+h+'.cover:after{display:none}'
      +h+'body.chon h1,'+h+'.cover h1{padding-left:0}'
      +h+'body.chon:before{position:fixed;inset:0;width:auto;aspect-ratio:auto;background:'+u('nen-'+n)+' center/cover no-repeat}'
      +h+'.cover{background:'+u('nen-'+n)+' center/cover no-repeat}'
      +h+'body.chon main{padding-bottom:100px}'
      +h+'body.chon main>:is(h2,.cu,.note),'+h+'.cover :is(ol,ul,.note){background:#ffffffd9;border-radius:12px;padding-top:.5em;padding-bottom:.5em}'
      +h+'body.chon main>:is(h2,.cu,.note),'+h+'.cover .note{padding-left:.8em;padding-right:.8em}';
  });
  css+='html[data-anh="5"]:not(.toi) body.chon:before,html[data-anh="5"]:not(.toi) .cover{background-size:360px;background-repeat:repeat}';
  // Mẫu lặp lại: trên màn hình rộng thì xếp gạch để khỏi bị phóng to
  css+='@media(min-width:800px){html:is([data-anh="3"],[data-anh="5"]):not(.toi) body.chon:before{background-size:480px;background-repeat:repeat}html[data-anh="2"]:not(.toi) body.chon:before{background-size:800px auto;background-position:50% 0;background-color:#fef9f4}}';
  var b='html[data-anh="4"]:not(.toi) ';
  css+=b+'body.chon:before{background:'+u('nen-4')+'}'+b+'body.chon:after{display:block;left:0;right:auto;top:0;bottom:auto;width:min(100%,560px);aspect-ratio:900/500;background:'+u('goc-non-la')+' 0 0/100% 100%}'
    +b+'body.chon header{padding-top:min(48vw,190px)}'
    +b+'.cover{background:'+u('goc-non-la')+' 0 0/78% auto no-repeat,'+u('nen-4')+'}'+b+'.cover header{padding-top:37%}'+b+'.cover header i{display:none}'+b+'.cuoi-bao{background:'+u('nen-4')+'}';
  css+='.doi-nen{margin-top:22px}.doi-nen div{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.doi-nen button{border:3px solid #cbbfae;border-radius:12px;background:#fff;color:#5a2d0c;font:inherit;font-size:.82em;padding:0 0 5px;overflow:hidden;cursor:pointer}.doi-nen button i{display:block;height:74px;margin-bottom:5px;background:#fbf6ea center/cover}.doi-nen button[aria-pressed=true]{border-color:#a31515;font-weight:bold}';
  var st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
  function dat(){H.dataset.anh=doc().anh||'1'}dat();
  window.HINH_NEN=DS.map(function(d){return [d[0],d[1]]});window.datHinhNen=dat;
  document.addEventListener('DOMContentLoaded',function(){
    var e=document.querySelector('.doi-nen div');if(!e)return;
    e.innerHTML=DS.map(function(d){return '<button type="button" data-n="'+d[0]+'"><i style="background-image:'+u(d[2])+'"></i>'+d[1]+'</button>'}).join('');
    function to(){e.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',x.dataset.n===H.dataset.anh)})}to();
    e.onclick=function(v){
      var x=v.target.closest('button');if(!x)return;var C=doc();C.anh=x.dataset.n;
      // Đang dùng nền đen thì trả về nền trắng để thấy được hình
      if(C.nen==='#121212'){C.nen='#ffffff';C.chu='#5a2d0c'}
      try{localStorage.setItem(K,JSON.stringify(C))}catch(q){}
      if(window.TC){for(var k in C)TC.C[k]=C[k];TC.mau()}else H.dataset.anh=C.anh;
      to();
    };
    document.addEventListener('doi-nen',to);
  });
})();
