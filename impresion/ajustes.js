/* Ajustes de datos SOLO para la revista impresa.
   Se carga después de ../data.js y reemplaza campos de algunos productos (por slug).
   Usar solo de forma transitoria, cuando un dato todavía no está en el catálogo online;
   en cuanto data.js lo incorpore, sacarlo de acá para que la revista siga sincronizada.
   Hoy está vacío: la revista lee todo de data.js. */
(function(){
  const AJ={
    // "bp5200dw":{ sum:"...", g:[...] },
  };
  for(const p of window.GP||[]) if(AJ[p.s]) Object.assign(p,AJ[p.s]);
})();
