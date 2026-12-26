import { useApi } from '../api/client'
import { useEffect, useState } from 'react'

export const names:Record<string,string>={QU:'Đang chờ',P:'Đang biên dịch',G:'Đang chấm',CE:'Lỗi biên dịch',IE:'Lỗi hệ thống',AB:'Đã dừng',RUN:'Đã chạy',AC:'Chính xác',WA:'Sai đáp án',PAC:'Đúng một phần',RTE:'Lỗi thực thi',TLE:'Quá thời gian',MLE:'Quá bộ nhớ',OLE:'Quá giới hạn đầu ra',IR:'Thao tác không hợp lệ',SC:'Bỏ qua'}
export function useResult(id:number|string|null){
  const [live,set]=useState(true)
  const request=useApi(id?'submissions/'+id:null,live?1100:0)
  const {data}=request
  useEffect(()=>{
    set(!request.error && (!data||data.rejudging||['QU','P','G'].includes(data.state)))
  },[data,id,request.error])
  return request
}
export function Verdict({item}:{item:any}){
  const code=item.verdict||item.state
  return <span className={'badge '+(['AC','RUN'].includes(code)?'level0':['QU','P','G','PAC'].includes(code)?'level1':'level2')} title={names[code]}>{names[code]&&!item.verdict?names[code]:code}</span>
}
