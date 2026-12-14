// lessons.js - bai hoc cap 2: du lieu tu level-2-essential/lessons/lessons.json (build.py nhung thanh LESSONS_JSON).
// Ham thuan. lessonDone chi la chi bao "da xong" (sao) - KHONG diem, KHONG luu, KHONG so sanh (Tuan 2026-12-04).
let LESSONS_DATA = typeof LESSONS_JSON !== 'undefined' ? LESSONS_JSON : null;

export function setLessons(data) { LESSONS_DATA = data; }
export function lessonMeta() { return LESSONS_DATA || { lessons: [], safety_common: [], colors: [], notes: [] }; }
export function lessonList() { return lessonMeta().lessons; }
export function lessonById(id) { return lessonList().find(l => l.id === id) || null; }

// cac op co mat trong chuong trinh (chuoi chinh + on + body long nhau)
export function opsUsed(doc) {
  const seen = new Set();
  const walk = list => {
    if (!Array.isArray(list)) return;
    for (const b of list) {
      if (!b || typeof b !== 'object') continue;
      if (typeof b.op === 'string') seen.add(b.op);
      walk(b.body);
    }
  };
  if (doc && typeof doc === 'object') { walk(doc.prog); walk(doc.on); }
  return seen;
}

export function lessonDone(lesson, doc) {
  const req = lesson && Array.isArray(lesson.required_ops) ? lesson.required_ops : [];
  const used = opsUsed(doc);
  if (!used.size) return false;
  return req.every(op => used.has(op));
}
