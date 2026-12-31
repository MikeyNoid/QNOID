import { useState } from 'react'
import type { FormEvent } from 'react'
import QnoidIcon from '../QnoidIcon'
import './Parano1dHub.css'

const categories = ['Parano1d blockchain research','Parano1d cryptography and security','Parano1d NFT collections','Parano1d meme coins / project tokens','Parano1d wallet relationships and transactions','Parano1d blockchain history and data','Parano1d protocol and network technology','Other Parano1d ecosystem suggestions']
// Enable submissions only when the public research intake is launched.
const intakeLive = false
const reviewOnly = !intakeLive || import.meta.env.VITE_QNOID_PREVIEW === '1' || window.location.protocol === 'file:'
type Draft = { category:string; question:string; details:string }
function requestBody(d: Draft) {
  return ['## Research scope','Parano1d ecosystem only','','## Research category',d.category,'','## Research question',d.question,'','## Public supporting information',d.details || 'None provided.','','I understand this is a public research request, not a guarantee of investigation or findings.'].join('\n')
}
export default function CommunityRequests({ onNavigate }: {onNavigate:(destination:string)=>void}) {
  const [category,setCategory] = useState(categories[0])
  const [question,setQuestion] = useState('')
  const [details,setDetails] = useState('')
  const [draft,setDraft] = useState<Draft|null>(null)
  const [copied,setCopied] = useState(false)
  function update() { setDraft(null); setCopied(false) }
  function review(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    if (!question.trim()) return
    setDraft({category,question:question.trim(),details:details.trim()})
    setCopied(false)
  }
  async function copyDraft() {
    if (!draft) return
    try { await navigator.clipboard.writeText(requestBody(draft)); setCopied(true) }
    catch { setCopied(false); const text=document.getElementById('community-draft-text') as HTMLTextAreaElement | null; text?.focus(); text?.select() }
  }
  const githubUrl=draft ? 'https://github.com/MikeyNoid/QNOID/issues/new?'+new URLSearchParams({
    title:'Parano1d research request: '+draft.question.replace(/\s+/g,' ').slice(0,80),body:requestBody(draft)
  }).toString() : ''
  return <>
    <div className="experiment-publication-navigation"><button type="button" onClick={()=>onNavigate('parano1d')}>← Back to Parano1d</button></div>
    <section className="hero parano1d-request-hero"><div className="eyebrow">PARANO1D ECOSYSTEM / COMMUNITY</div><h1>Community Research <span>Requests.</span></h1><p>Community research requests are exclusively for the Parano1d ecosystem. Suggest a topic QNOID could investigate independently and explain in a future research publication.</p>{!intakeLive && <p className="notice"><strong style={{color:'#F1C578'}}>Not live yet.</strong> The form below is a preview. Research request submissions will open when the service is launched.</p>}</section>
    <div className="community-request-grid">
      <section className="panel community-request-panel">
        <h2>Propose a research question</h2>
        <form onSubmit={review} className="community-form">
          <label htmlFor="request-category">Research category</label>
          <select id="request-category" value={category} onChange={e=>{setCategory(e.target.value);update()}}>{categories.map(c=><option key={c}>{c}</option>)}</select>
          <label htmlFor="request-question">Your research question <span className="community-required">*</span></label>
          <textarea required id="request-question" rows={5} maxLength={500} value={question} onChange={e=>{setQuestion(e.target.value);update()}} placeholder="What would you like QNOID to investigate about Parano1d?"/>
          <span className="community-character-count">{question.length}/500</span>
          <label htmlFor="request-details">Supporting public information <span className="muted">(optional)</span></label>
          <textarea id="request-details" maxLength={1500} rows={4} value={details} onChange={e=>{setDetails(e.target.value);update()}} placeholder="Public Parano1d documentation, collection IDs or transaction references…"/>
          <p className="community-privacy"><QnoidIcon name="verification" size={21}/><span>Do not include seed phrases, private keys, contact details or other sensitive personal information. Any eventual GitHub submission will be public.</span></p>
          <button type="submit" className="community-primary" disabled={!question.trim()}>Review research request →</button>
        </form>
        {draft&&<div className="community-draft" role="status">
          <h3>Review your request</h3>
          <textarea id="community-draft-text" rows={8} value={requestBody(draft)} readOnly aria-label="Prepared research request"/>
          <div className="community-draft-actions">
            <button className="qnoid-copy-button" type="button" onClick={copyDraft}>{copied?'Copied!':'Copy request'}</button>
            {reviewOnly?<button className="community-primary" type="button" disabled>{intakeLive ? 'Continue to GitHub (preview)' : 'Submission not live yet'}</button>:<a className="community-primary" href={githubUrl} target="_blank" rel="noreferrer">Continue to GitHub ↗</a>}
          </div>
          <p className="ownership-note">{reviewOnly?'Preview only. Nothing has been submitted or transmitted.':'You will review and submit the request yourself on GitHub. A GitHub account is required.'}</p>
        </div>}
      </section>
      <aside className="community-request-aside">
        <section className="panel"><h2>{intakeLive ? 'How requests are handled' : 'How requests will be handled'}</h2>
          <ol className="community-steps">
            <li><strong>Submit a question</strong><p>Describe your Parano1d question and provide public evidence or references if available.</p></li>
            <li><strong>Research feasibility review</strong><p>QNOID reviews whether the topic concerns Parano1d, what data is available and whether the question can be answered independently.</p></li>
            <li><strong>Verify and publish</strong><p>Selected investigations may become reproducible reports in the Research Library, with clear assumptions and limitations.</p></li>
          </ol>
          <p className="ownership-note">Requests are not guaranteed to be accepted, and no preferred outcome can be requested. The proposed intake uses a reviewed public GitHub issue; no new backend or wallet connection is needed.</p>
        </section>
        <section className="panel"><h3>Explore independent research</h3><p>See the machine-checked Parano1d ownership proof investigation as an example of the type of research QNOID can undertake.</p><button type="button" className="qnoid-copy-button" onClick={()=>onNavigate('ownership-proofs')}>View research →</button></section>
      </aside>
    </div>
  </>
}
