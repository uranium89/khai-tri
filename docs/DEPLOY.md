# Triển khai

## Đích

- Production: https://khai-tri.vercel.app
- Vercel project: `khai-tri`, scope `uraniums-projects-fcbd27f7`
- Repo: https://github.com/uranium89/khai-tri

## Cách chạy

```bash
cd ~/Projects/khai-tri
vercel link --yes --project khai-tri
vercel --prod --yes
```

Vercel chạy `python3 tools/build.py` rồi phục vụ `dist/`. Cấu hình ở `vercel.json`.
`.vercelignore` loại `.venv`, `.tools`, `.fonts`, `.prompts`, `logs`, `dist`, nguồn cache và các khối dịch.

## Kiểm tra sau khi deploy

```bash
curl -s https://khai-tri.vercel.app/ | grep -o '<title>[^<]*</title>'
curl -sI https://khai-tri.vercel.app/epub/the-prince.epub | grep -i content-type
```

Kỳ vọng: `<title>Khai Trí · Sách cổ điển Việt ngữ</title>` và `application/epub+zip`.

## Đã gặp

- `vercel link` tạo `.env.local` và tự thêm `.env*` vào `.gitignore`. Không commit tệp này.
- Tên miền `khai-tri.vercel.app` thuộc scope này. Nếu 404, kiểm tra project đang trỏ đúng scope, đừng đoán theo tên.
- Build không cần `npm install`. Không thêm `package.json` để tránh Vercel dựng sai framework.
- `trailingSlash: true` để `/sach/<slug>/` phục vụ `index.html`. Trang chương có đuôi `.html` nên không bị ảnh hưởng.
