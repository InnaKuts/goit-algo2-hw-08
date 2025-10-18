from collections import deque
import time


class SlidingWindowRateLimiter:
    def __init__(self, window_size: int = 10, max_requests: int = 1):
        self.window_size = window_size
        self.max_requests = max_requests
        self.user_windows = {}
    
    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        if user_id not in self.user_windows:
            return
        
        window = self.user_windows[user_id]
        while window and current_time - window[0] > self.window_size:
            window.popleft()
        
        if not window:
            del self.user_windows[user_id]

    def can_send_message(self, user_id: str) -> bool:
        current_time = time.time()
        self._cleanup_window(user_id, current_time)
        
        if user_id not in self.user_windows:
            return True
        
        return len(self.user_windows[user_id]) < self.max_requests

    def record_message(self, user_id: str) -> bool:
        if not self.can_send_message(user_id):
            return False
        
        current_time = time.time()
        
        if user_id not in self.user_windows:
            self.user_windows[user_id] = deque()
        
        self.user_windows[user_id].append(current_time)
        return True

    def time_until_next_allowed(self, user_id: str) -> float:
        current_time = time.time()
        self._cleanup_window(user_id, current_time)
        
        if user_id not in self.user_windows or len(self.user_windows[user_id]) < self.max_requests:
            return 0.0
        
        oldest_message_time = self.user_windows[user_id][0]
        time_until_oldest_expires = self.window_size - (current_time - oldest_message_time)
        
        return max(0.0, time_until_oldest_expires)

