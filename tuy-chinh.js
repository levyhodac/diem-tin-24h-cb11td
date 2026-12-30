// Thanh Tùy chỉnh dùng chung cho trang chọn báo và các cuốn báo. Lựa chọn được nhớ trên máy của từng người.
(function(){
  var K='diemtin-tuychinh',MAC={nen:'#ffffff',chu:'#5a2d0c',font:'Roboto',co:'1',be:'1',anh:'1'},C={};
  var TRANG_DAU=document.body.classList.contains('chon'),$=function(i){return document.getElementById(i)};
  try{C=JSON.parse(localStorage.getItem(K))||{}}catch(e){}
  for(var k in MAC)if(!C[k])C[k]=MAC[k];
  var CHU_SANG=[['#5a2d0c','Nâu'],['#000000','Đen'],['#0a2a66','Xanh đậm']],CHU_TOI=[['#ffffff','Trắng'],['#ffe9a8','Vàng nhạt'],['#bfe3ff','Xanh nhạt']];
  var CHON=[['co','Cỡ chữ',[['0.85','Nhỏ'],['1','Vừa'],['1.2','To'],['1.45','Rất to']]],
    ['font','Kiểu chữ',[['Roboto','Roboto'],['Be Vietnam Pro','Be Vietnam'],['Noto Serif','Có chân']]],
    ['nen','Màu nền',[['#ffffff','Trắng'],['#fff6dc','Vàng nhạt'],['#e3f1e5','Xanh nhạt'],['#121212','Đen']]],
    ['chu','Màu chữ',[]],['anh','Hình nền bìa báo',window.HINH_NEN||[]],['be','Bé cò',[['1','Hiện'],['0','Ẩn']]]];
  if(TRANG_DAU)CHON.splice(4,1); // trang đầu đã có mục đổi hình nền riêng
  var st=document.createElement('style');
  st.textContent='#tb{position:fixed;left:50%;transform:translateX(-50%);bottom:68px;width:min(calc(100% - 12px),560px);max-height:calc(100dvh - 76px);overflow:auto;z-index:99;box-sizing:border-box;background:#fff;color:#3a2a20;border:1.5px solid #cbbfae;border-radius:14px;box-shadow:0 4px 18px #0003;padding:12px;font:17px/1.3 Roboto,Arial,sans-serif}#tb[hidden]{display:none}#tb div{margin-bottom:10px}#tb b{display:block;margin-bottom:5px}#tb span{display:flex;flex-wrap:wrap;gap:6px}'
    +'#tb button{flex:1 1 auto;min-height:44px;padding:0 6px;border:1px solid #b9ada0;border-radius:9px;background:#fff;color:#3a2a20;font:16px Roboto,Arial,sans-serif;cursor:pointer}#tb button[aria-pressed=true]{background:#ffd9e3;border-color:#f0a9bc;font-weight:bold}#tb button[aria-pressed=true]:before{content:"✓ "}#tb button.mau[aria-pressed=true]{border:3px solid #f7a9be}'
    +'#tb .cuoi{display:flex;gap:8px;margin:0}#tb .cuoi button{flex:1;background:#d5efd6;border-color:#a5cfa8;font-weight:bold}';
  document.head.appendChild(st);
  function toi(c){return c==='#121212'}
  function luu(){try{localStorage.setItem(K,JSON.stringify(C))}catch(e){}}
  function ss(k,v){try{if(v===undefined){v=sessionStorage.getItem(k);sessionStorage.removeItem(k);return v}sessionStorage.setItem(k,v)}catch(e){}}
  var tb=$('tb');
  function ve(){
    tb.querySelector('.ds').innerHTML=CHON.map(function(g){
      var o=g[0]==='chu'?(toi(C.nen)?CHU_TOI:CHU_SANG):g[2];
      return '<div><b>'+g[1]+'</b><span>'+o.map(function(x){
        var s=g[0]==='nen'?'background:'+x[0]+';color:'+(toi(x[0])?'#fff':'#3a2a20'):g[0]==='chu'?'background:'+C.nen+';color:'+x[0]:g[0]==='font'?"font-family:'"+x[0]+"'":'';
        return '<button type="button" class="'+(g[0]==='nen'||g[0]==='chu'?'mau':'')+'" data-k="'+g[0]+'" data-v="'+x[0]+'" style="'+s+'" aria-pressed="'+(C[g[0]]===x[0])+'">'+x[1]+'</button>'}).join('')+'</span></div>'}).join('');
  }
  function mau(){
    var H=document.documentElement,r=H.style,d=toi(C.nen),ds=d?CHU_TOI:CHU_SANG;
    if(!ds.some(function(x){return x[0]===C.chu}))C.chu=ds[0][0]; // chữ luôn đọc được trên nền
    H.classList.toggle('toi',d);H.classList.toggle('an-co',C.be==='0');H.dataset.anh=C.anh;
    r.setProperty('--nen',C.nen);r.setProperty('--chu',C.chu);r.setProperty('--font','"'+C.font+'",Arial,sans-serif');r.setProperty('--co',C.co);
    r.setProperty('--nhan',d?'#ff9a9a':'#a31515');r.setProperty('--link',d?'#8cc4ff':'#0b4f9e');
    ve();
  }
  tb.innerHTML='<div class="ds" style="margin:0"></div><div class="cuoi"><button type="button" id="lai">Về mặc định</button><button type="button" id="an">Ẩn thanh này</button></div>';
  function hien(v){tb.hidden=!v;$('mo').setAttribute('aria-expanded',v)}
  var TC=window.TC={C:C,ss:ss,mau:mau,dangXem:function(){return ''}};
  function taiLai(){ss('dt-mo','1');ss('dt-bai',TC.dangXem());location.reload()}
  $('mo').onclick=function(){hien(tb.hidden)};$('an').onclick=function(){hien(false)};
  $('lai').onclick=function(){for(var k in MAC)C[k]=MAC[k];luu();if(TRANG_DAU){mau();document.dispatchEvent(new Event('doi-nen'))}else taiLai()};
  tb.addEventListener('click',function(e){
    var b=e.target.closest('[data-k]');if(!b||C[b.dataset.k]===b.dataset.v)return;
    var k=b.dataset.k;C[k]=b.dataset.v;mau();luu();
    // Trong cuốn báo, đổi chữ hoặc bìa thì phải dàn trang lại
    if(!TRANG_DAU&&/^(co|font|be|anh)$/.test(k))taiLai();
  });
  mau();if(ss('dt-mo')&&!TRANG_DAU)hien(true);
})();
