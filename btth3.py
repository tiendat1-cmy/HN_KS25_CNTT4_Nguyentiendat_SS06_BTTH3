from fastapi import FastAPI
from pydantic import BaseModel, Field


class CreateRoom(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    capacity: int = Field(..., gt=0)
    status: str


class UpdateRoom(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    capacity: int = Field(..., gt=0)
    status: str


class CreateRoomBooking(BaseModel):
    room_id: int
    class_name: str = Field(..., min_length=1)
    student_count: int = Field(..., gt=0)
    date: str
    slot: str


app = FastAPI()
rooms = [
    {
        "id": 1,
        "code": "R101",
        "name": "Room 101",
        "capacity": 30,
        "status": "AVAILABLE",
    },
    {
        "id": 2,
        "code": "R102",
        "name": "Room 102",
        "capacity": 20,
        "status": "AVAILABLE",
    },
    {
        "id": 3,
        "code": "R103",
        "name": "Room 103",
        "capacity": 40,
        "status": "MAINTENANCE",
    },
]
room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING",
    }
]


# lấy ra danh sách phòng học
@app.get("/rooms")
def get_room():
    if not rooms:
        return {"message": "Danh sách hiện đang trống"}
    return {"data": rooms, "message": "Lấy toàn bộ danh sách phòng học"}


# Thêm phòng học
@app.post("/rooms")
def create_room(room: CreateRoom):
    # kiểm tra status
    if room.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        return {"message": "status không hợp lệ"}

    is_duplicate_code = next((r for r in rooms if r["code"] == room.code), None)

    if is_duplicate_code:
        return {"message": "code phòng học đã tồn tại"}

    new_room = {
        "id": len(rooms) + 1,
        "code": room.code,
        "name": room.name,
        "capacity": room.capacity,
        "status": room.status,
    }

    rooms.append(new_room)

    return {"message": "Thêm phòng học thành công", "data": new_room}


# Lấy chi tiết phòng học
@app.get("/rooms/{room_id}")
def get_room_by_id(room_id: int):
    room = next((r for r in rooms if r["id"] == room_id), None)

    if room is None:
        return {"message": "Không tìm thấy phòng học"}

    return {"message": "Lấy chi tiết phòng học", "data": room}


# Cập nhật thông tin phòng học
@app.put("/rooms/{room_update_id}")
def update_room(room_update_id: int, update_room: UpdateRoom):
    room = next((r for r in rooms if r["id"] == room_update_id), None)

    if room is None:
        return {"message": "ko tìm thấy phòng học"}

    # kiểm tra status
    if update_room.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        return {"message": "status không hợp lệ"}

    is_duplicate_code = next(
        (
            r
            for r in rooms
            if r["code"] == update_room.code and r["id"] != room_update_id
        ),
        None,
    )

    if is_duplicate_code:
        return {"message": "code phòng học đã tồn tại"}

    room["code"] = update_room.code
    room["name"] = update_room.name
    room["capacity"] = update_room.capacity
    room["status"] = update_room.status

    return {"message": "cập nhật phòng học thành công", "data": room}


# Xóa phòng học
@app.delete("/rooms/{delete_room_id}")
def delete_room(delete_room_id: int):
    delete_room = next((r for r in rooms if r["id"] == delete_room_id), None)

    if delete_room is None:
        return {"message": "ko tìm thấy phòng học"}

    rooms.remove(delete_room)
    return {"message": "Xóa phòng học thành công", "data": delete_room}


# Đặt lịch sử dụng phòng học
@app.post("/room-bookings")
def create_room_booking(room_booking: CreateRoomBooking):
    room = next((r for r in rooms if r["id"] == room_booking.room_id), None)

    if room is None:
        return {"message": "ko tìm thấy phòng học"}

    if room["status"] != "AVAILABLE":
        return {"message": "status không hợp lệ"}

    if room_booking.student_count > room["capacity"]:
        return {"message": "số lượng học viên vượt quá số lượng của phòng"}

    if room_booking.slot not in ["MORNING", "AFTERNOON", "EVENING"]:
        return {"message": "ca học ko hợp lệ"}

    is_duplicate_booking = next(
        (
            b
            for b in room_bookings
            if b["room_id"] == room_booking.room_id
            and b["date"] == room_booking.date
            and b["slot"] == room_booking.slot
        ),
        None,
    )

    if is_duplicate_booking:
        return {"message": "các phòng học ko đc trùng lịch hoặc ca học"}

    new_booking = {
        "id": len(room_bookings) + 1,
        "room_id": room_booking.room_id,
        "class_name": room_booking.class_name,
        "student_count": room_booking.student_count,
        "date": room_booking.date,
        "slot": room_booking.slot,
    }

    room_bookings.append(new_booking)

    return {
        "message": "Đặt phòng thành công",
        "data": new_booking,
    }


# Xem danh sách đặt lịch phòng học
@app.get("/room-bookings")
def get_room_booking():
    return {"message": "Danh sách đặt lịch phòng học", "data": room_bookings}