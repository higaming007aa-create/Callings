from flask import Flask, request
from flask_socketio import SocketIO, emit
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Jate jekono device/browser theke request block na hoy
socketio = SocketIO(app, cors_allowed_origins="*")

# Online-e jara apeksha korche tader real-time queue list
waiting_users = []

@app.route('/')
def home():
    return "OmeVoice Python Signaling Server is 100% Active!"

# User jakhon server-e connect hobe
@socketio.on('connect')
def handle_connect():
    print(f"New User Connected! Session ID: {request.sid}")

# Auto matching loop trigger
@socketio.on('find-match')
def handle_find_match(data):
    my_peer_id = data.get('peerId')
    user_sid = request.sid  # Socket unique session ID
    
    current_user = {"sid": user_sid, "peerId": my_peer_id}
    
    # Check kora hocche waiting list-e keu line-e apeksha korche kina
    if len(waiting_users) > 0:
        # Prothom line-e thaka stranger-ke queue theke ber kora holo
        stranger = waiting_users.pop(0)
        
        # Duijon user-kei parallelly Peer ID exchange kore deya holo
        emit('match-found', {"partnerPeerId": stranger["peerId"]}, room=current_user["sid"])
        emit('match-found', {"partnerPeerId": current_user["peerId"]}, room=stranger["sid"])
        
        print(f"Successfully Matched: {current_user['peerId']} <--> {stranger['peerId']}")
    else:
        # Online-e ekhon keu faka na thakle eke waiting list-e rakha holo
        waiting_users.append(current_user)
        emit('status-update', {"msg": "Searching for someone online... 🔍"}, room=current_user["sid"])

# User app bondho korle ba disconnect hole queue list clean kora
@socketio.on('disconnect')
def handle_disconnect():
    global waiting_users
    # Disconnected user jodi waiting list-e thake tobe take remove kora holo
    waiting_users = [user for user in waiting_users if user["sid"] != request.request.sid if hasattr(request, 'sid') else request.sid]
    print(f"User disconnected: {request.sid}")

if __name__ == '__main__':
    # Server-ti locally 5000 port-e open kora holo
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)