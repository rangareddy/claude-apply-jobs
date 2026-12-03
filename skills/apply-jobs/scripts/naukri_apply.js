// India-only helper for Naukri "Quick apply" chatbots. Build window.__PROFILE from profile.yml first (see error text below).
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const P=window.__PROFILE; if(!P||!P.years) throw new Error('Set window.__PROFILE = {years:{skill:n}, expected_ctc, current_ctc, total_experience, notice_text, city_regex:'bangalore|bengaluru'} from profile.yml first');
const YEARS=P.years;
const done=()=>!location.pathname.startsWith('/job-listings')||document.body.innerText.includes('Similar opportunities');
async function sendText(t){const el=document.querySelector('div.textArea');el.focus();el.innerText=t;el.dispatchEvent(new InputEvent('input',{bubbles:true}));await sleep(400);document.querySelector('.sendMsg').click();await sleep(2800);}
async function pick(re){const o=[...document.querySelectorAll('.chatbot_DrawerContentWrapper label, .ssrc__label')].find(e=>re.test(e.innerText.trim()));if(!o)return false;o.click();await sleep(300);document.querySelector('.sendMsg').click();await sleep(2800);return true;}
const btn=[...document.querySelectorAll('button')].find(b=>b.innerText.includes('Quick apply'));
if(!btn) 'NO_QUICK_APPLY_BUTTON'; else {
btn.click(); await sleep(3500); const log=[];
for(let i=0;i<12;i++){
 if(done()){log.push('DONE');break;}
 const q=([...document.querySelectorAll('.chatbot_ListItem, [class*="botMsg"]')].map(e=>e.innerText.trim()).filter(Boolean).pop()||'');
 const opts=[...document.querySelectorAll('.chatbot_DrawerContentWrapper label, .ssrc__label')].map(e=>e.innerText.trim());
 const ql=q.toLowerCase(); log.push(q);
 if(/thank you/.test(ql)){await sleep(3000);continue;}
 if(/notice period/.test(ql)){ if(opts.length){ if(!await pick(/Available now|Immediate|15 days or less|0 ?days/i)){log.push('NO_OPT '+opts.join('|'));break;} } else await sendText(P.notice_text); continue;}
 if(/expected (ctc|salary|compensation)/.test(ql)){await sendText(String(P.expected_ctc));continue;}
 if(/current (ctc|salary|compensation)/.test(ql)){await sendText(String(P.current_ctc));continue;}
 if(/total (years of )?experience|overall experience/.test(ql)){await sendText(String(P.total_experience));continue;}
 if(new RegExp('(relocat|willing to (work|join) (from|in|at)? ?('+P.city_regex+'))').test(ql) && opts.length){ if(!await pick(/^yes/i)){log.push('NO_OPT '+opts.join('|'));break;} continue;}
 if(/managed (engineering )?teams?|direct reports|people manag/.test(ql) && opts.length){ if(!await pick(/^yes/i)){log.push('NO_OPT '+opts.join('|'));break;} continue;}
 if(/start immediately|join immediately/.test(ql) && opts.length){ if(!await pick(/^yes/i)){log.push('NO_OPT '+opts.join('|'));break;} continue;}
 const m=ql.match(/experience (do you have )?in (.+?)\?/);
 if(m){ const sk=m[2].trim(); const key=Object.keys(YEARS).filter(k=>new RegExp('(^|[^a-z])'+k+'([^a-z]|$)').test(sk)).sort((a,b)=>b.length-a.length)[0]; if(key===undefined){log.push('UNKNOWN_SKILL:'+sk);break;} await sendText(String(YEARS[key])); continue;}
 log.push('UNHANDLED opts='+opts.join('|')); break;
}
log; }
