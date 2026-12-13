/* shared by the participants' knob and the trainer's page */
window.KZ=(function(){
  var API='https://script.google.com/macros/s/AKfycbyBNrVHrYiiqFyYUuTtO4sICQx-JyJOOuR9FxYH2TPizY8oKaM01_WbO1Yd5p7VW5g5dg/exec';
  function call(p){
    var ctl=new AbortController(), t=setTimeout(function(){ctl.abort()},20000);
    return fetch(API+'?'+new URLSearchParams(p),{credentials:'omit',cache:'no-store',signal:ctl.signal})
      .then(function(r){return r.json()}).finally(function(){clearTimeout(t)});
  }
  function words(v){
    var a=Math.abs(v);
    if(a<=15) return 'הקצב טוב';
    return (a<=45?'קצת ':a<=80?'':'הרבה ')+(v>0?'יותר מהר':'יותר לאט');
  }
  return {call:call,words:words};
})();
