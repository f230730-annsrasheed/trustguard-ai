import { useState } from 'react'
import { analyzeExtracted, extractScreenshots } from '../services/api'
import type { AnalysisResult } from '../types/analysis'

export function ScreenshotUpload({ consent, onResult }: { consent:boolean; onResult:(result:AnalysisResult)=>void }) {
  const [files,setFiles]=useState<File[]>([]),[text,setText]=useState(''),[confidence,setConfidence]=useState<number|null>(null),[uncertainties,setUncertainties]=useState<string[]>([]),[error,setError]=useState(''),[busy,setBusy]=useState(false)
  async function extract(){
    setError(''); if(!consent){setError('Confirm intentional submission below before uploading.');return} if(!files.length){setError('Choose at least one screenshot.');return}
    setBusy(true)
    try{const result=await extractScreenshots(files);setText(result.messages.map(message=>`${message.speaker}: ${message.text}`).join('\n'));setConfidence(result.extraction_confidence);setUncertainties(result.uncertainties)}catch(reason){setError(reason instanceof Error?reason.message:'Extraction failed.')}finally{setBusy(false)}
  }
  async function analyze(){
    if(!consent){setError('Confirm intentional submission before analysis.');return} setBusy(true);setError('')
    try{onResult(await analyzeExtracted(text,consent))}catch(reason){setError(reason instanceof Error?reason.message:'Analysis failed.');setBusy(false)}
  }
  return <div className="p-5 sm:p-7">
    <h2 className="font-display text-xl font-bold text-white">Upload chat screenshots</h2><p className="mt-2 text-sm leading-6 text-slate-400">PNG, JPEG, or WebP only. Up to five images, 8 MB each. Images are held in private temporary files and deleted after extraction.</p>
    <input aria-label="Chat screenshots" type="file" multiple accept="image/png,image/jpeg,image/webp" onChange={event=>setFiles(Array.from(event.target.files??[]))} className="mt-5 block w-full rounded-xl border border-dashed border-slate-600 p-5 text-sm text-slate-300 file:mr-4 file:rounded-lg file:border-0 file:bg-teal-400 file:px-4 file:py-2 file:font-bold file:text-ink"/>
    {!text&&<button disabled={busy} onClick={extract} className="mt-5 w-full rounded-xl bg-teal-400 px-5 py-4 font-bold text-ink hover:bg-teal-300 disabled:opacity-50">{busy?'Extracting securely…':'Extract visible messages'}</button>}
    {text&&<div className="mt-5"><div className="mb-2 flex flex-wrap justify-between gap-2"><label htmlFor="extracted" className="font-bold text-white">Review and correct extracted text</label><span className="text-xs text-slate-400">{Math.round((confidence??0)*100)}% extraction confidence</span></div><textarea id="extracted" value={text} onChange={event=>setText(event.target.value)} className="h-64 w-full resize-y rounded-xl border border-line bg-[#071421] p-4 font-mono text-sm leading-6 text-slate-200 outline-none focus:border-teal-400/50"/>{uncertainties.length>0&&<ul className="mt-3 text-xs text-amber-200">{uncertainties.map(item=><li key={item}>— {item}</li>)}</ul>}<p className="mt-3 text-xs text-slate-500">Only this user-approved text will enter analysis. Correct OCR or speaker errors first.</p><button disabled={busy} onClick={analyze} className="mt-5 w-full rounded-xl bg-teal-400 px-5 py-4 font-bold text-ink hover:bg-teal-300 disabled:opacity-50">{busy?'Analyzing…':'Analyze approved text'}</button></div>}
    {error&&<div role="alert" className="mt-4 rounded-lg border border-red-400/20 bg-red-400/5 px-4 py-3 text-sm text-red-300">{error}</div>}
  </div>
}
