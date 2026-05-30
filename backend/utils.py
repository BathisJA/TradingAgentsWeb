import threading

class ThreadLocalStdout:
    def __init__(self, original_stdout):
        self.original_stdout = original_stdout
        self.local = threading.local()

    def write(self, data):
        buffer = getattr(self.local, 'buffer', None)
        if buffer is not None:
            buffer.write(data)
        self.original_stdout.write(data)

    def flush(self):
        self.original_stdout.flush()

    def set_buffer(self, buffer):
        self.local.buffer = buffer
