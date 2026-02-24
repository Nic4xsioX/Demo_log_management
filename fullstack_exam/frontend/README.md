# Frontend (React + Vite)

UI สำหรับ Log Management Demo

## Tech Stack
- React + Vite
- Recharts (charts)
- React Router
- fetch API

## หน้าที่มี
- **Login** - เข้าสู่ระบบ (admin/admin123, viewer1/viewer1123)
- **Dashboard** - Top IP/User/EventType, กราฟ, Timeline, Filter (time, source)
- **Alerts** - แสดง Rules และ Recent Firings

## การรัน (dev)
```bash
cd frontend
npm install
npm run dev
```

## Build
```bash
npm run build
```
Output: dist/

## Environment
- `VITE_API_URL` - URL ของ Backend API (ว่าง = same origin, ใช้ nginx proxy ใน prod)
