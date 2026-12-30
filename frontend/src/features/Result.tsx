import { Badge as UiBadge } from '@/components/ui/badge'
import { useApi } from '../api/client'
import { useEffect, useState } from 'react'

export const names:Record<string,string>={QU:'Đang chờ',P:'Đang biên dịch',G:'Đang chấm',CE:'Lỗi biên dịch',IE:'Lỗi hệ thống',AB:'Đã dừng',RUN:'Đã chạy',AC:'Chính xác',WA:'Sai đáp án',PAC:'Đúng một phần',RTE:'Lỗi thực thi',TLE:'Quá thời gian',MLE:'Quá bộ nhớ',OLE:'Quá giới hạn đầu ra',IR:'Thao tác không hợp lệ',SC:'Bỏ qua'}
export const advice:Record<string,string>={
  WA:'Kiểm tra định dạng đầu ra và các trường hợp biên. Thử lại với một bộ dữ liệu nhỏ có đáp án đã biết.',
  PAC:'Bạn đã đạt một phần số điểm. Xem các nhóm test chưa đạt để chọn phần cần cải thiện.',
  CE:'Đọc lỗi biên dịch đầu tiên bên dưới. Kiểm tra ngôn ngữ đã chọn và dòng báo lỗi.',
  RTE:'Kiểm tra chỉ số mảng, phép chia cho 0 và các trường hợp dữ liệu rỗng.',
  TLE:'Thử với dữ liệu lớn nhất của đề. Kiểm tra vòng lặp và độ phức tạp của thuật toán.',
  MLE:'Kiểm tra kích thước mảng, số bản sao dữ liệu và độ sâu đệ quy.',
  OLE:'Kiểm tra vòng lặp in kết quả và xóa các dòng in dùng để dò lỗi.',
  IE:'Máy chấm gặp sự cố. Giữ nguyên mã và kiểm tra lại trạng thái máy chấm trước khi gửi lại.',
}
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
  return <UiBadge variant="ghost" className={'badge '+(['AC','RUN'].includes(code)?'level0':['QU','P','G','PAC'].includes(code)?'level1':'level2')} title={names[code]}>{names[code]&&!item.verdict?names[code]:code}</UiBadge>
}
