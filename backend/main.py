import cv2
import firebase_admin
from firebase_admin import credentials, firestore
from ultralytics import YOLO
from routing import get_dynamic_map, find_shortest_path, get_route_coordinates

# --- 1. FIREBASE SETUP ---
cred = credentials.Certificate("serviceAccountKey.json")
if not firebase_admin._apps: 
    firebase_admin.initialize_app(cred)
db = firestore.client()

# --- 2. AI SETUP ---
model = YOLO('yolov8n.pt') 
cap = cv2.VideoCapture(0)

print("PathNova PRO Engine Started... Listening to App Search Bar.")

frame_counter = 0
UPDATE_INTERVAL = 10 
current_destination = "Library" # Default starting point

while cap.isOpened():
    success, frame = cap.read()
    if not success: break

    # --- 3. VISION: Count the crowd ---
    results = model(frame, classes=0, verbose=False)
    person_count = len(results[0].boxes) if results[0].boxes else 0
    
    is_crowded = person_count > 5
    status = "Red" if is_crowded else "Green"
    crowded_areas = ['Canteen'] if is_crowded else []

    # --- 4. THE CLOUD SYNC & ROUTING ---
    frame_counter += 1
    if frame_counter % UPDATE_INTERVAL == 0:
        
        # A. Read the Frontend Search Bar!
        try:
            req_doc = db.collection('system').document('requests').get()
            if req_doc.exists:
                # Get the target from the dropdown, default to Library if empty
                current_destination = req_doc.to_dict().get('target_destination', 'Library')
        except Exception as e:
            print("Database read error, defaulting to Library.")

        # B. Calculate the path to their requested destination
        current_map = get_dynamic_map(crowded_areas)
        total_cost, best_route = find_shortest_path(current_map, 'Entrance', current_destination)
        route_coords = get_route_coordinates(best_route)

        # C. Push the Live Updates back to the App
        db.collection('campus_map').document('Canteen').set({
            'count': person_count, 'status': status
        }, merge=True)

        db.collection('system').document('navigation').set({
            'recommended_route': best_route,
            'route_coordinates': route_coords,
            'route_cost': total_cost
        }, merge=True)
        
        print(f"Target: {current_destination} | Crowd: {person_count} | Route: {' -> '.join(best_route)}")

    # --- 5. VISUALS: Laptop Screen ---
    annotated_frame = results[0].plot()
    cv2.putText(annotated_frame, f"Dest: {current_destination}", (20, 40), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
    cv2.putText(annotated_frame, f"Canteen Traffic: {person_count} ({status})", (20, 80), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255) if is_crowded else (0, 255, 0), 2)
    
    cv2.imshow("PathNova Backend Server", annotated_frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()