import type { AnalysisResult, ImageExtraction } from '../types/analysis'
const API_URL = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8001'
export async function analyzeConversation(conversation:string, consent_confirmed:boolean):Promise<AnalysisResult>{
  const response=await fetch(`${API_URL}/api/v1/analyze/text`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({conversation,consent_confirmed,save_result:false})})
  const body=await response.json().catch(()=>({detail:'The server returned an unreadable response.'}))
  if(!response.ok) throw new Error(typeof body.detail==='string'?body.detail:'Analysis could not be completed.')
  return body as AnalysisResult
}

export async function analyzeExtracted(conversation:string, consent_confirmed:boolean):Promise<AnalysisResult>{
  const response=await fetch(`${API_URL}/api/v1/analyze/extracted`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({conversation,consent_confirmed,save_result:false})})
  const body=await response.json().catch(()=>({detail:'The server returned an unreadable response.'}))
  if(!response.ok) throw new Error(typeof body.detail==='string'?body.detail:'Analysis could not be completed.')
  return body as AnalysisResult
}

export async function extractScreenshots(files:File[]):Promise<ImageExtraction>{
  const form=new FormData()
  files.forEach(file=>form.append('files',file))
  const response=await fetch(`${API_URL}/api/v1/extract/images`,{method:'POST',body:form})
  const body=await response.json().catch(()=>({detail:'The server returned an unreadable response.'}))
  if(!response.ok) throw new Error(typeof body.detail==='string'?body.detail:'Screenshot extraction failed.')
  return body as ImageExtraction
}

export async function submitFeedback(payload:{analysis_id:string;usefulness:'yes'|'no';expected_risk:'too_low'|'reasonable'|'too_high';current_risk_band:string;comment:string}):Promise<void>{
  const response=await fetch(`${API_URL}/api/v1/feedback`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)})
  const body=await response.json().catch(()=>({detail:'The server returned an unreadable response.'}))
  if(!response.ok) throw new Error(typeof body.detail==='string'?body.detail:'Feedback could not be saved.')
}
