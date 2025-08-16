
import cv2
import numpy as np
import time

class ObjectDetector:
    def __init__(self, model_path="yolov3.weights", config_path="yolov3.cfg", classes_path="coco.names"):
        self.net = cv2.dnn.readNet(model_path, config_path)
        self.classes = []
        with open(classes_path, "r") as f:
            self.classes = [line.strip() for line in f.readlines()]
        self.layer_names = self.net.getLayerNames()
        self.output_layers = [self.layer_names[i[0] - 1] for i in self.net.getUnconnectedOutLayers()]
        self.colors = np.random.uniform(0, 255, size=(len(self.classes), 3))

    def detect_objects(self, frame):
        height, width, channels = frame.shape

        blob = cv2.dnn.blobFromImage(frame, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
        self.net.setInput(blob)
        outs = self.net.forward(self.output_layers)

        class_ids = []
        confidences = []
        boxes = []
        for out in outs:
            for detection in out:
                scores = detection[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                if confidence > 0.5:
                    center_x = int(detection[0] * width)
                    center_y = int(detection[1] * height)
                    w = int(detection[2] * width)
                    h = int(detection[3] * height)

                    x = int(center_x - w / 2)
                    y = int(center_y - h / 2)

                    boxes.append([x, y, w, h])
                    confidences.append(float(confidence))
                    class_ids.append(class_id)

        indexes = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)
        objects = []
        font = cv2.FONT_HERSHEY_PLAIN
        if len(indexes) > 0:
            for i in indexes.flatten():
                x, y, w, h = boxes[i]
                label = str(self.classes[class_ids[i]])
                color = self.colors[class_ids[i]]
                confidence = str(round(confidences[i], 2))
                cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                cv2.putText(frame, label + " " + confidence, (x, y + 20), font, 2, color, 2)
                objects.append({"label": label, "box": (x, y, w, h)})
        return frame, objects

def analyze_traffic(objects):
    # Simple anomaly detection logic (can be improved with more sophisticated methods)
    for obj in objects:
        if obj["label"] == "car":
            x, y, w, h = obj["box"]
            if w > 200:  # Example: Detect unusually large cars
                print("Anomaly: Large car detected!")
            if y < 50: # Example: Detect cars driving in the sky (obviously wrong)
                print("Anomaly: Car flying!")

def main():
    # Create a dummy video stream (replace with your actual video source)
    cap = cv2.VideoCapture(0) # Use 0 for default camera

    # Load pre-trained YOLOv3 model (replace with your actual paths)
    detector = ObjectDetector(model_path="yolov3.weights", config_path="yolov3.cfg", classes_path="coco.names")

    if not cap.isOpened():
        print("Error opening video stream or file")

    while(cap.isOpened()):
        ret, frame = cap.read()
        if ret == True:
            frame, objects = detector.detect_objects(frame)
            analyze_traffic(objects)

            cv2.imshow('Frame', frame)

            # Press Q on keyboard to exit
            if cv2.waitKey(25) & 0xFF == ord('q'):
                break
        else:
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    # Create dummy files for the YOLO model and class names
    # In a real application, these files would be downloaded or provided
    with open("yolov3.weights", "w") as f:
        f.write("Dummy YOLO weights")
    with open("yolov3.cfg", "w") as f:
        f.write("Dummy YOLO config")
    with open("coco.names", "w") as f:
        f.write("person\ncar\ntruck")

    main()