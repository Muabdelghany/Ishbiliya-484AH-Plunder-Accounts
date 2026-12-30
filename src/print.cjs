const {chromium}=require('playwright'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
const b=await chromium.launch({timeout:90000,headless:true,args:['--disable-background-networking']});
try{for(let n of process.argv.slice(2)){
const pg=await b.newPage();await pg.route(/^https?:/, r=>r.abort());await pg.emulateMedia({media:'print'});
await pg.goto(pathToFileURL(path.join(__dirname,n+'.html')).href);
await pg.evaluate(()=>document.fonts.ready);
console.log(n,await pg.evaluate(()=>Array.from(document.querySelectorAll('article'),a=>Math.round(a.querySelector('footer').getBoundingClientRect().top-a.querySelector('main').getBoundingClientRect().bottom))));
await pg.pdf({path:path.join(__dirname,'..',n.startsWith('chat')?'conversations':'output/pdf',n+'.pdf'),format:'A4',preferCSSPageSize:true,printBackground:true,tagged:true,outline:true});
await pg.close();
}}finally{await b.close()}
})()
