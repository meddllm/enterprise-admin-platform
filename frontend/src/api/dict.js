import request from './request'

// ── 字典类型 ──
export function getDictTypes(params) { return request({ url: '/dict/dict-types/', params }) }
export function getDictType(id) { return request({ url: `/dict/dict-types/${id}/` }) }
export function createDictType(data) { return request({ url: '/dict/dict-types/', method: 'post', data }) }
export function updateDictType(id, data) { return request({ url: `/dict/dict-types/${id}/`, method: 'put', data }) }
export function deleteDictType(id) { return request({ url: `/dict/dict-types/${id}/`, method: 'delete' }) }

// ── 字典条目 ──
export function getDictEntries(params) { return request({ url: '/dict/dict-entries/', params }) }
export function createDictEntry(data) { return request({ url: '/dict/dict-entries/', method: 'post', data }) }
export function updateDictEntry(id, data) { return request({ url: `/dict/dict-entries/${id}/`, method: 'put', data }) }
export function deleteDictEntry(id) { return request({ url: `/dict/dict-entries/${id}/`, method: 'delete' }) }

// 公开接口（按字典类型编码获取条目列表）
export function getDictEntriesByType(typeCode) {
  return request({ url: '/dict/entries-by-type/', params: { type: typeCode } })
}
