from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit, join_room, leave_room

app = Flask(__name__)
app.config['SECRET_KEY'] = 'gizli123'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

waiting_males = []
waiting_females = []

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('join_queue')
def handle_join(data):
    gender = data['gender']
    user_id = request.sid
    join_room(user_id) 

    if gender == 'erkek':
        if waiting_females:
            partner = waiting_females.pop(0)
            room = f"room_{partner}"
            join_room(room, sid=user_id)
            join_room(room, sid=partner)
            emit('matched', {'room': room, 'msg': 'Bir KADIN ile eşleştiniz!', 'role': 'caller'}, room=user_id)
            emit('matched', {'room': room, 'msg': 'Bir ERKEK ile eşleştiniz!', 'role': 'receiver'}, room=partner)
        else:
            if user_id not in waiting_males: waiting_males.append(user_id)
            emit('status', {'msg': 'Uygun bir kadın aranıyor...'}, room=user_id)
            
    elif gender == 'kadin':
        if waiting_males:
            partner = waiting_males.pop(0)
            room = f"room_{user_id}"
            join_room(room, sid=user_id)
            join_room(room, sid=partner)
            emit('matched', {'room': room, 'msg': 'Bir ERKEK ile eşleştiniz!', 'role': 'caller'}, room=user_id)
            emit('matched', {'room': room, 'msg': 'Bir KADIN ile eşleştiniz!', 'role': 'receiver'}, room=partner)
        else:
            if user_id not in waiting_females: waiting_females.append(user_id)
            emit('status', {'msg': 'Uygun bir erkek aranıyor...'}, room=user_id)

@socketio.on('next_user')
def handle_next(data):
    room = data.get('room')
    if room:
        emit('partner_left', room=room, include_self=False)
        leave_room(room)

@socketio.on('send_message')
def handle_message(data):
    room = data.get('room')
    msg = data.get('message')
    if room:
        emit('receive_message', {'msg': msg, 'sender': request.sid}, room=room)

@socketio.on('video_signal')
def handle_video_signal(data):
    room = data.get('room')
    emit('video_signal', data, room=room, include_self=False)

if __name__ == '__main__':
    socketio.run(app, debug=True)
