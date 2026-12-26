// IDs in this table match the numbers in the guide. Indices elsewhere are zero based.
const groups=[
  ['Todas las postales',PLACES.map((_,i)=>i+1)],
  ['A pie de calle',[10,9,31,30,6,5,7,8,32]],
  ['Cerro de los Ángeles',[4,2,1,3]],
  ['Perales del Río',[37,25,26,28]],
  ['El Bercial y el norte',[13,34,12,11,14,36,17,15,39,16]],
  ['Sector 3 y el oeste',[19,20,40,21,22]],
  ['San Isidro y el sur',[18,35,38,24,23]],
  ['Detalles del Centro',[33,27,29,7,6,5]]
].map(([label,ids])=>[label,ids.map(n=>n-1)]);
const captions=[
  'Gira desde la basílica hacia la explanada. Entre los dos monumentos hay un casete de Radio 13.',
  'La espadaña de la ermita asoma junto al convento. Sigue el borde del pinar para volver a la explanada.',
  'Junto al monumento antiguo, gira para comparar las dos siluetas del Cerro.',
  'Mira hacia abajo para seguir la carretera de subida entre los pinos.',
  'La primera misión comienza en esta plaza. Álex y el deportivo naranja aparecen junto a la fuente.',
  'Sigue la línea de los toldos, los bancos y los escaparates hacia el norte.',
  'Levanta la vista hacia la torre del reloj. La postal 29 acerca el chapitel.',
  'Busca la entrada del Hospitalillo. La postal 27 te lleva al patio.',
  'Segunda parada del paseo de Radio 13, a poca distancia de Getafe Central.',
  'La entrada acristalada de la estación es el punto de partida de «A pie de calle».',
  'La primera entrega para Radio 13 termina en la universidad, en Las Margaritas.',
  'Localiza el acceso a la estación de Las Margaritas Universidad.',
  'En el segundo capítulo recogerás los carteles del concierto en El Bercial.',
  'Gira sobre Getafe Norte para ver las gradas del Coliseum y la cubierta de la tribuna.',
  'Desde El Casar puedes continuar hacia Los Molinos o buscar el Pórtico de Getafe.',
  'La carrera del tercer capítulo pasa por Los Molinos y El Casar.',
  'Mira hacia el ruedo y recorre el perímetro de la plaza desde arriba.',
  'Busca la ermita en el parque de San Isidro. La fuente del parque está en la postal 35.',
  'El Conservatorio y la biblioteca Jorge Luis Borges son las dos paradas en Sector 3.',
  'Gira para ver el entorno de la biblioteca y su conexión con el Conservatorio.',
  'Sigue la orilla de Los Lagos desde el aire. En el juego se puede entrar al agua a pie.',
  'Identifica la fachada del Hospital Universitario, al oeste del casco urbano.',
  'Fíjate en las naves y los accesos viarios del polígono de San Marcos.',
  'El aeroclub es ficticio. En el juego, abre el garaje con G para localizar la avioneta y el helicóptero.',
  'La parroquia actual de Perales y el antiguo Caserío son dos lugares distintos.',
  'Gira para mirar la espadaña y la nave sin cubierta del antiguo Caserío de Perales.',
  'Desde el patio del Hospitalillo puedes observar la galería y las columnas.',
  'Busca el cauce y las orillas del Manzanares. En el juego puedes recorrer el río en lancha.',
  'La cámara está elevada para ver la cubierta y el remate de la torre de la Magdalena.',
  'Cuarta parada de Radio 13. Desde la portada, sigue hacia los toldos de la calle Madrid.',
  'Busca los leones que tiran del carro. Es la tercera parada del paseo.',
  'Aquí termina la grabación de ambiente para Radio 13. Acércate a la fuente con la postal 33.',
  'Mira la fuente desde la plaza de las Eras. Gira para localizar la zona de bancos.',
  'Fíjate en los colores de la pérgola del recinto ferial y en la sombra sobre los bancos.',
  'Puedes seguir el paseo por San Isidro hasta la ermita, en la postal 18.',
  'Desde la Fuente de la Afición, orienta el mapa hacia el Coliseum.',
  'El C-212 de la glorieta da la bienvenida a Perales del Río. Busca las hélices bajo las alas.',
  'El Saeta recuerda el pasado aeronáutico de Getafe. El C-212 de Perales está en la postal 37.',
  'Busca la estructura del Pórtico de Getafe en el entorno de El Casar.',
  'Recorre la plaza con la mirada y compárala con la vista aérea de Buenavista.'
];
function normalized(value){
  return value.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')
    .replace(/[.,·\/-]/g,' ').replace(/sector\s*(iii|3)\b/g,'sector 3')
    .replace(/\s+/g,' ').trim();
}
function distance(a,b){return Math.hypot(a[0]-b[0],a[1]-b[1]);}
function metres(value){
  return value<1000?Math.round(value)+' m':(value/1000).toFixed(1).replace('.',',')+' km';
}
function nearestIds(p){
  return PLACES.map((_,id)=>id).sort((a,b)=>distance(PLACES[a].location,p)-distance(PLACES[b].location,p));
}
const byName=new Map(PLACES.map((p,i)=>[normalized(p.name),i]));
const directory=SEARCH.map(row=>({row,key:normalized(row[0]),id:byName.get(normalized(row[0]))}));
function withoutLinks(s){
  return s.split(' ').filter(t=>!['de','del','la','las','los'].includes(t)).join(' ');
}
function matches(s){
  const key=normalized(s);
  if(!key)return [];
  const all=key.split(' ');
  let tokens=all.length>2?all.filter(t=>!['de','del','la','las','los'].includes(t)):all;
  if(!tokens.length)tokens=all;
  const compact=withoutLinks(key);
  const results=[];
  for(const entry of directory){
    if(tokens.some(t=>!entry.key.includes(t)))continue;
    const rank=entry.row[3]-(entry.key===key?32:compact&&withoutLinks(entry.key)===compact?20:
      entry.key.startsWith(key)?12:entry.key.includes(' '+key)?5:0);
    results.push({...entry,rank});
  }
  results.sort((a,b)=>a.rank-b.rank||a.key.localeCompare(b.key,'es',{numeric:true}));
  return results;
}
