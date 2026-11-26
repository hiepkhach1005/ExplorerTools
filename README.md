# ExplorerTools

Thêm các tiện ích vào menu chuột phải của Windows Explorer:

| Mục menu | Chức năng |
|---|---|
| **Copy file name** | Copy tên file (kèm đuôi) vào clipboard. Chọn nhiều file thì mỗi tên nằm trên một dòng. |
| **Chuyển đổi định dạng ảnh** ▸ | Chuyển ảnh sang PNG, JPG, WebP, AVIF, BMP, TIFF, GIF hoặc ICO, kèm mức chất lượng. |

Trên Windows 11, các mục này nằm trong menu đầy đủ: bấm **Show more options** hoặc giữ **Shift** khi bấm chuột phải.

## Yêu cầu

- Windows 10/11
- Python 3.10 trở lên, đã thêm vào PATH (cần có `pythonw.exe`)

## Cài đặt

```powershell
git clone <repo-url> C:\wsrc\ExplorerTools
cd C:\wsrc\ExplorerTools
pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

Script ghi vào `HKCU` nên **không cần quyền admin** và chỉ áp dụng cho tài khoản hiện tại.

Menu gọi thẳng các file trong thư mục `tools\`, vì vậy **đừng xóa hay di chuyển thư mục project** sau khi cài. Nếu có di chuyển hoặc cài lại Python, chạy lại `install.ps1`.

## Gỡ cài đặt

```powershell
powershell -ExecutionPolicy Bypass -File .\uninstall.ps1
```

## Chuyển đổi định dạng ảnh

**Định dạng đầu vào:** jpg, jpeg, jfif, png, webp, avif, bmp, gif, tif, tiff, ico, heic, heif và ảnh RAW (cr2, cr3, nef, arw, dng, orf, rw2, raf, pef, srw).

**Định dạng đầu ra:**

| Định dạng | Tùy chọn | Ghi chú |
|---|---|---|
| PNG | – | Không mất dữ liệu |
| JPG | 100% / 90% / 80% / 60% | Nền trong suốt được thay bằng màu trắng |
| WebP | 100% / 90% / 80% / 60% | 100% = lossless |
| AVIF | 100% / 80% / 60% | |
| BMP, TIFF (LZW), GIF | – | |
| ICO | – | Gồm các kích thước 16 đến 256 px |

- File mới được lưu **cạnh file gốc**, file gốc giữ nguyên. Nếu đã có file trùng tên thì lưu thành `ten (1).jpg`, `ten (2).jpg`…
- Có thể chọn nhiều ảnh rồi chuyển một lượt.
- Ảnh được xoay theo EXIF. Với JPG/WebP/AVIF/PNG/TIFF, dữ liệu EXIF được giữ lại.
- Ảnh RAW được giải mã bằng `rawpy` (LibRaw), dùng cân bằng trắng của máy ảnh.
- Nếu có lỗi, một hộp thoại sẽ hiện tên file và nội dung lỗi.

Chạy bằng dòng lệnh:

```powershell
python tools\image_convert.py <png|jpg|webp|avif|bmp|tiff|gif|ico> <1-100> <file> [file ...]
python tools\image_convert.py jpg 90 "D:\Photos\IMG_4536.CR2"
```

## Cấu trúc project

```
ExplorerTools/
├─ tools/
│  ├─ copy_file_name.py   # Copy file name
│  └─ image_convert.py    # Chuyển đổi định dạng ảnh
├─ install.ps1            # Đăng ký menu (HKCU)
├─ uninstall.ps1          # Gỡ menu
└─ requirements.txt
```

## Registry được tạo

- `HKCU\Software\Classes\*\shell\CopyFileName`
- `HKCU\Software\Classes\*\shell\ImageConvert`: menu cha, lọc theo đuôi file bằng `AppliesTo`
- `HKCU\Software\Classes\ExplorerTools.ImageConvert\shell\*`: các mục menu con

## Thêm định dạng hoặc mức chất lượng

1. Thêm một dòng vào mảng `$items` trong `install.ps1`.
2. Nếu là định dạng mới, thêm xử lý trong hàm `convert()` của `tools/image_convert.py`.
3. Chạy lại `install.ps1`.

## Lưu ý

- `requirements.txt` giới hạn `pillow-heif<1.9` vì từ bản 1.9 thư viện này yêu cầu Pillow 13.
- Muốn mục menu hiện ngay ở menu rút gọn của Windows 11 thì phải viết shell extension (IExplorerCommand) và đóng gói MSIX. Project này chưa làm phần đó.

## License

MIT, xem [LICENSE](LICENSE).
