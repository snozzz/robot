import cv2
from ultralytics import YOLO
import pytesseract
import glob

# 加载预训练的YOLOv8模型
person_model = YOLO('yolov8n.pt') 

def recognize_person(image_path):
    """识别图片中的人数"""
    img = cv2.imread(image_path)
    results = person_model(img)
    person_count = 0

    for result in results:
        boxes = result.boxes
        for box in boxes:
            # 检查检测到的类别是否是'person' (类别id 0)
            if int(box.cls[0]) == 0:
                person_count += 1
                # 绘制边界框
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(img, 'Person', (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,255,0), 2)

    print(f"--- 结果: {image_path} ---")
    print(f"检测到的人数: {person_count}")

    # 显示带标注的图片
    cv2.imshow(f"Person Detection - {image_path}", img)
    cv2.waitKey(0)

def recognize_license_plate(image_path):
    """识别图片中的车牌号"""
    img = cv2.imread(image_path)
    gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 使用Tesseract进行OCR
    # 注：为了提高准确率，实际应用中需要先用目标检测模型定位车牌区域
    # 这里为了简化，直接对全图进行OCR
    plate_text = pytesseract.image_to_string(gray_img, config='--psm 6')

    print(f"--- 结果: {image_path} ---")
    print(f"识别到的车牌文本: {plate_text.strip()}")

    # 显示原图
    cv2.imshow(f"License Plate OCR - {image_path}", img)
    cv2.waitKey(0)


if __name__ == "__main__":
    # 假设采集的图片按顺序命名
    image_files = sorted(glob.glob("capture_*.png"))

    if len(image_files) < 3:
        print("错误：未找到足够的采集图片。请先运行导航与拍照脚本。")
    else:
        # 识别人员区域1
        recognize_person(image_files[0])

        # 识别人员区域2
        recognize_person(image_files[1])

        # 识别车牌
        recognize_license_plate(image_files[2])

        cv2.destroyAllWindows()
        print("\n识别完成。")