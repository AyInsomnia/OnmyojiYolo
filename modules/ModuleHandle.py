import threading
from os.path import join, abspath, dirname, exists
import winsound


class HandleSet:
    def __init__(self):
        super().__init__()
        self.sound_map = {
            "error": "error.mp3",
            "end": "end.wav",
            "start": "start.mp3"
        }
        self.sounds_dir = join(abspath(dirname(__file__)), "sounds")

    def play_sounds(self, flag):
        """播放声音

        Args:
            flag: 声音类型，支持 "error", "end", "start"
        """
        if flag in self.sound_map:
            sound_file = join(self.sounds_dir, self.sound_map[flag])
            if exists(sound_file):
                winsound.PlaySound(sound_file, winsound.SND_FILENAME)
            else:
                print(f"警告: 声音文件 {sound_file} 不存在")
        else:
            print(f"警告: 无效的声音标志 '{flag}'")

    def play_in_thread(self, flag):
        """在新线程中播放声音"""
        thread = threading.Thread(
            target=self._thread_play_sounds,
            args=(flag,),
            daemon=True
        )
        thread.start()

    def _thread_play_sounds(self, flag):
        """线程实际调用的内部方法"""
        self.play_sounds(flag)
