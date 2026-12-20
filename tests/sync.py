"""Run with Python Playwright and Chromium. No GitHub traffic or credentials."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil

html = (Path(__file__).resolve().parents[1] / "index.html").read_text()
html = html.replace("render(); grow();\ntry{ const sw=", """
window.testBox={get db(){return db},syncNow,get state(){return badgeState},
get error(){return badgeErr},setToken,commit,baseKey,renderLibrary};
render(); grow();
try{ const sw=""")
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(viewport={"width":390,"height":844}, service_workers="block")
    page.route("**/*", lambda route: route.fulfill(content_type="text/html", body=html)
               if route.request.url=="https://test.invalid/" else route.abort())
    page.on("pageerror",lambda e: print(e))
    page.goto("https://test.invalid/")
    print(page.evaluate("""async ()=>{
      const t=window.testBox,d=t.db;
      function check(ok,msg){if(!ok)throw Error(msg+' '+t.error)}
      const blobs=new Map(), files=new Map([['images/test.png','image'],['ai/other.md','manual']]);
      let writes=0,changes,fail=false,privateRepo=true,edit=false;
      async function put(path,text){
        const bytes=new TextEncoder().encode(text);
        const id=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-1',
          new TextEncoder().encode('blob '+bytes.length+'\\0'+text))),x=>x.toString(16).padStart(2,'0')).join('');
        files.set(path,id);blobs.set(id,text);
      }
      const read=p=>blobs.get(files.get(p));
      window.fetch=async (url,opt)=>{
        const path=new URL(url).pathname.split('/').slice(4).join('/');
        const body=opt.body&&JSON.parse(opt.body);
        const reply=x=>Response.json(x);
        if(!path)return reply({private:privateRepo});
        if(path==='git/ref/heads/main')return reply({object:{sha:'head'}});
        if(path==='git/commits/head')return reply({tree:{sha:'root'}});
        if(path==='git/trees/root')return reply({tree:[...files].map(([path,sha])=>({path,sha}))});
        if(path.startsWith('git/blobs/')){
          const sha=path.split('/').pop();
          return reply({sha,encoding:'base64',content:btoa(unescape(encodeURIComponent(blobs.get(sha))))});
        }
        if(path==='git/trees'){changes=body.tree;return reply({sha:'next'})}
        if(path==='git/commits'){check(body.parents[0]==='head','parent');return reply({sha:'new'})}
        if(path==='git/refs/heads/main'){
          check(body.force===false,'force');
          if(fail)return new Response('',{status:422});
          if(edit){t.db.chars[0].name='編集中';edit=false;}
          writes++;
          for(const x of changes)if(x.sha===null)files.delete(x.path);else await put(x.path,x.content);
          return reply({object:{sha:'new'}});
        }
        throw Error(path);
      };
      t.setToken('dummy');
      d.chars=[{id:'a',name:'架空A',images:[{path:'images/test.png',caption:'仮'}],qa:{q:'回答'}},{id:'b',name:'架空B'}];
      d.questions=[{id:'q',text:'設問'}];
      d.rels=[{id:'r',a:'a',b:'b',nab:'呼称A',nba:'呼称B',ab:'感情',detail:'詳細'}];
      d.timelines=[{id:'tl',name:'仮年表',mode:'ad'}];
      d.events=[{id:'ev',timelineId:'tl',chars:['a'],title:'イベント',year:2}];
      d.tmems=[{id:'tm',timelineId:'tl',charId:'a',label:'在籍先',y:1}];
      d.plots=[{id:'p',title:'展開',chars:['a']}];
      d.xcharts=[{id:'x',top:'上軸',pins:{a:{x:0,y:1,note:'コメント'}}}];
      d.folders=[{id:'ss',name:'会話',tlId:'tl'},{id:'other',name:'新規'}];
      d.memos=[{id:'m',folderId:'ss',text:'文'.repeat(100)+'末尾',tags:['b','a'],no:1,when:{y:2}},
               {id:'n',folderId:'other',text:'無印',no:2}];
      const sync=async()=>{await t.syncNow();check(t.state==='ok','sync')};
      await sync();
      const a=read('ai/characters/a.md');
      for(const str of ['呼称A','呼称B','感情','詳細','回答','イベント','在籍先','展開','上軸','コメント','test.png','仮','架空A (a) + 架空B (b)']) check(a.includes(str),str);
      check(!a.includes('末尾')&&read('ai/conversations/memo-m.md').includes('末尾'),'preview');
      check(read('ai/notes/folder-other.md').includes('無印')&&read('ai/index.md').includes('分類不明'),'unknown');
      await sync();check(writes===1,'no-op '+changes.map(x=>x.path));
      t.db.chars[0].name='変更';fail=true;await t.syncNow();
      check(t.state==='error'&&writes===1,'failure');
      fail=false;await sync();check(!changes.some(x=>x.path.includes('folder-other')),'delta');
      const path='ai/questions.md', questions=()=>read(path);
      check(questions().includes('回答済み：変更')&&questions().includes('未回答：架空B'),'rename');
      t.db.questions.push({id:'other',text:'設問',cat:'★仮',order:3},
        {id:'first',text:'先頭',cat:'★仮',order:2},{id:'pin',text:'優先',cat:'重要',order:1});
      t.db.chars[0].qa.other='　 ';
      t.db.chars[1].qx=[{id:'own',text:'専用',a:''},{id:'own2',text:'追加',a:'非掲載本文'}];
      await sync();
      const text=questions(), sha=files.get(path);
      check(read('ai/index.md').includes('](questions.md) '+sha)&&
        JSON.parse(read('ai/manifest.json')).files[path]===sha,'question SHA');
      check(/### 重要.*優先.*### ★仮.*先頭.*設問.*回答済み：なし.*未回答：変更、架空B.*### カテゴリなし.*設問.*回答済み：変更/s.test(text),'category order and id');
      const own=text.split('## キャラクター固有の質問')[1];
      check(!own.includes('変更')&&/専用.*未回答：架空B.*追加.*回答済み：架空B/s.test(own)&&!text.includes('非掲載本文'),'own');
      t.db.chars[1].qx[1].a='更新本文';
      await sync();
      check(!changes.some(x=>x.path===path)&&read('ai/characters/b.md').includes('更新本文'),'answer only');
      Object.assign(t.db.questions.find(q=>q.id==='other'),{text:'新版',order:0});
      t.db.chars[0].qa.other='入力';
      delete t.db.chars[0].qa.q;
      await sync();
      check(/★仮.*新版.*回答済み：変更.*先頭.*重要.*カテゴリなし.*未回答：変更、架空B/s.test(questions()),'reorder and answer');
      t.db.questions=t.db.questions.filter(q=>q.id!=='first');
      t.db.deletedQuestions.push({id:'first',deletedAt:20});
      t.db.questions.find(q=>q.id==='other').cat='通常';
      t.db.chars.push({id:'third',name:'架空C'});
      await sync();
      check(!/先頭|★仮/.test(questions())&&/重要.*通常.*新版.*未回答：架空B、架空C/s.test(questions()),'delete and add');
      t.db.chars.pop();t.db.deletedChars.push({id:'third',deletedAt:21});
      await sync();check(!questions().includes('架空C'),'removed character');
      const count=writes;
      await sync();check(writes===count,'questions no-op');
      t.db.memos.shift();t.db.deletedMemos.push({id:'m',deletedAt:10});
      await sync();check(!files.has('ai/conversations/memo-m.md')&&files.has('images/test.png')&&files.has('ai/other.md'),'cleanup');
      await put('ai/characters/b.md','manual');
      await t.syncNow();check(t.state==='error'&&read('ai/characters/b.md')==='manual','manual');
      t.db.chars.pop();t.db.deletedChars.push({id:'b',deletedAt:10});
      await sync();check(read('ai/characters/b.md')==='manual','preserve manual');
      privateRepo=false;await t.syncNow();check(t.state==='error','public');
      privateRepo=true;edit=true;t.db.chars[0].name='途中';await t.syncNow();
      check(t.db.chars[0].name==='編集中','in flight');await sync();
      const remote=JSON.parse(read('data.json'));remote.chars[0].name='別端末';
      await put('data.json',JSON.stringify(remote));t.db.chars[0].name='端末';
      await t.syncNow();check(t.state==='error'&&t.error.includes('競合')&&t.db.chars[0].name==='端末','conflict');
      return 'PASS';
    }"""))
    page.evaluate('''localStorage.setItem("sosaku-works-v1",JSON.stringify({
      active:"w2",works:[{id:"w2",repo:"test-second",name:"test"}]}))''')
    page.reload()
    assert page.evaluate("testBox.db.chars.length===0 && testBox.baseKey.endsWith(':w2:base:test-second')")
    browser.close()
