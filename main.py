import os
import sys
import subprocess
import glob
import time
import shutil
import urllib.request
import zipfile
import io

ERROR_LOG_LINES = 10

STRINGS = {
    'en': {
        'welcome': "=== FFmpeg & RIFE Batch Processor (AIGC Tools v1.7) ===",
        'enter_input_path': "Enter Input Path (File or Folder): ",
        'enter_output_path': "Enter Output Path (Default: Project 'output' folder): ",
        'invalid_path': "Invalid path. Please try again.",
        'select_function': "Select Function:",
        'opt_1': "1. Traditional Interpolation (minterpolate) - CPU",
        'opt_1_ai': "2. AI Interpolation (RIFE) - GPU/High Quality",
        'opt_1_ai_disabled': "2. AI Interpolation (RIFE) - [DISABLED: bin/rife not found]",
        'opt_2': "3. Convert / Transcode",
        'opt_3': "4. Extract Audio (MP3)",
        'opt_exit': "0. Exit",
        'choice': "Enter choice: ",
        'invalid_choice': "Invalid choice or function disabled.",
        'press_enter': "Press Enter to continue...",
        'select_fps': "Select Target FPS:",
        'fps_24': "1. 24 fps",
        'fps_30': "2. 30 fps",
        'fps_60': "3. 60 fps",
        'select_format': "Select Output Format:",
        'fmt_mp4_h264': "1. MP4 (H.264)",
        'fmt_mp4_h265': "2. MP4 (H.265/HEVC)",
        'fmt_mp4_av1': "3. MP4 (AV1) - GPU RTX 40+",
        'fmt_mkv': "4. MKV",
        'fmt_mov': "5. MOV",
        'fmt_gif': "6. High Quality GIF",
        'select_hw': "Select Hardware Acceleration:",
        'hw_cpu': "1. CPU (Quality/Slow)",
        'hw_gpu': "2. GPU (NVIDIA NVENC - Fast)",
        'confirm_settings': "\n=== Confirm Settings ===",
        'input': "Input:  {}",
        'output': "Output: {}",
        'function': "Task:   {}",
        'hardware': "Device: {}",
        'proceed': "Proceed? (y/n): ",
        'report_header': "\n=== Processing Report ===",
        'total': "Total Files: {}",
        'success': "Success:     {}",
        'failed': "Failed:      {}",
        'downloading_rife': "Downloading RIFE module from GitHub (approx. 50MB)...",
        'rife_ready': "RIFE module installed successfully."
    },
    'tc': {
        'welcome': "=== FFmpeg & RIFE 批次處理工具 (AIGC Tools v1.7) ===",
        'enter_input_path': "請輸入來源路徑 (檔案或資料夾): ",
        'enter_output_path': "請輸入輸出路徑 (預設: 專案 output 資料夾): ",
        'invalid_path': "路徑無效，請重試。",
        'select_function': "請選擇功能:",
        'opt_1': "1. 傳統補幀 (minterpolate) - CPU/慢",
        'opt_1_ai': "2. AI 補幀 (RIFE) - GPU/高品質",
        'opt_1_ai_disabled': "2. AI 補幀 (RIFE) - [未啟用: 正在下載組件...]",
        'opt_2': "3. 轉檔/編碼 (Convert)",
        'opt_3': "4. 提取音訊 (Extract Audio)",
        'opt_exit': "0. 離開",
        'choice': "請輸入選項: ",
        'invalid_choice': "無效選項或功能未啟用。",
        'press_enter': "按 Enter 鍵繼續...",
        'select_fps': "選擇目標 FPS (傳統模式):",
        'fps_24': "1. 24 fps",
        'fps_30': "2. 30 fps",
        'fps_60': "3. 60 fps",
        'select_format': "選擇輸出格式:",
        'fmt_mp4_h264': "1. MP4 (H.264)",
        'fmt_mp4_h265': "2. MP4 (H.265/HEVC)",
        'fmt_mp4_av1': "3. MP4 (AV1) - GPU 需 RTX 40系",
        'fmt_mkv': "4. MKV",
        'fmt_mov': "5. MOV",
        'fmt_gif': "6. 高畫質 GIF",
        'select_hw': "選擇編碼硬體 (Encoding):",
        'hw_cpu': "1. CPU (慢/畫質優先)",
        'hw_gpu': "2. GPU (NVIDIA NVENC - 極速)",
        'confirm_settings': "\n=== 設定確認 ===",
        'input': "來源:   {}",
        'output': "輸出:   {}",
        'function': "任務:   {}",
        'hardware': "硬體:   {}",
        'proceed': "開始執行? (y/n): ",
        'report_header': "\n=== 執行報告 ===",
        'total': "總檔案數: {}",
        'success': "成功:     {}",
        'failed': "失敗:     {}",
        'downloading_rife': "正在從 GitHub 下載 RIFE AI 組件 (約 50MB)...",
        'rife_ready': "RIFE 組件安裝完成。"
    }
}

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_files(input_path):
    if os.path.isfile(input_path):
        return [input_path]
    elif os.path.isdir(input_path):
        extensions = {'*.mp4', '*.mkv', '*.avi', '*.mov', '*.flv', '*.wmv', '*.ts', '*.webm', '*.m4v'}
        files = []
        for ext in extensions:
            files.extend(glob.glob(os.path.join(input_path, '**', ext), recursive=True))
        return sorted(list(set(files)))
    else:
        return []

def get_ffmpeg_path():
    venv_path = sys.prefix
    if os.name == 'nt':
        venv_ffmpeg = os.path.join(venv_path, 'Scripts', 'ffmpeg.exe')
    else:
        venv_ffmpeg = os.path.join(venv_path, 'bin', 'ffmpeg')
    if os.path.exists(venv_ffmpeg):
        return venv_ffmpeg
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        pass
    if shutil.which('ffmpeg'):
        return 'ffmpeg'
    return None

def check_and_setup_rife(lang_dict):
    project_root = os.path.dirname(os.path.abspath(__file__))
    bin_dir = os.path.join(project_root, 'bin')
    rife_dir = os.path.join(bin_dir, 'rife')
    rife_exe = os.path.join(rife_dir, 'rife-ncnn-vulkan.exe')

    if os.path.exists(rife_exe):
        return True

    print(lang_dict['downloading_rife'])
    url = "https://github.com/nihui/rife-ncnn-vulkan/releases/download/20221029/rife-ncnn-vulkan-20221029-windows.zip"
    
    try:
        with urllib.request.urlopen(url) as response:
            with zipfile.ZipFile(io.BytesIO(response.read())) as z:
                extract_root = os.path.join(bin_dir, 'temp_extract')
                z.extractall(extract_root)
                
                # Find the inner folder name (usually rife-ncnn-vulkan-yyyymmdd-windows)
                inner_folder = None
                for item in os.listdir(extract_root):
                    if os.path.isdir(os.path.join(extract_root, item)) and 'rife' in item:
                        inner_folder = os.path.join(extract_root, item)
                        break
                
                if inner_folder:
                    if os.path.exists(rife_dir):
                        shutil.rmtree(rife_dir)
                    shutil.move(inner_folder, rife_dir)
                    shutil.rmtree(extract_root)
                    print(lang_dict['rife_ready'])
                    return True
                else:
                    return False
    except Exception as e:
        print(f"Download failed: {e}")
        return False

def get_rife_path():
    project_root = os.path.dirname(os.path.abspath(__file__))
    rife_bin = os.path.join(project_root, 'bin', 'rife', 'rife-ncnn-vulkan.exe')
    if os.path.exists(rife_bin):
        return rife_bin
    return None

def run_rife_pipeline(ffmpeg_bin, rife_bin, input_file, output_file, use_gpu_encode=False):
    project_root = os.path.dirname(os.path.abspath(__file__))
    temp_dir = os.path.join(project_root, 'temp_rife')
    rife_root = os.path.dirname(rife_bin)
    model_dir = os.path.join(rife_root, 'rife-v4.6')
    
    if not os.path.exists(model_dir):
        model_dir = os.path.join(rife_root, 'rife')
        if not os.path.exists(model_dir):
            model_dir = rife_root
            
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    in_frames_dir = os.path.join(temp_dir, 'in_frames')
    out_frames_dir = os.path.join(temp_dir, 'out_frames')
    os.makedirs(in_frames_dir, exist_ok=True)
    os.makedirs(out_frames_dir, exist_ok=True)

    try:
        cmd_probe = [ffmpeg_bin, '-i', input_file]
        proc = subprocess.run(cmd_probe, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True)
        fps = 30.0
        import re
        match = re.search(r'(\d+(?:\.\d+)?) fps', proc.stderr)
        if match:
            fps = float(match.group(1))

        cmd_extract = [ffmpeg_bin, '-i', input_file, '-vsync', '0', os.path.join(in_frames_dir, '%08d.png')]
        subprocess.run(cmd_extract, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

        cmd_rife = [rife_bin, '-i', in_frames_dir, '-o', out_frames_dir, '-m', os.path.dirname(rife_bin), '-n', '16']
        subprocess.run(cmd_rife, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        
        target_fps = fps * 2
        cmd_encode = [ffmpeg_bin, '-y', '-framerate', str(target_fps), '-i', os.path.join(out_frames_dir, '%08d.png')]
        cmd_encode.extend(['-i', input_file, '-map', '0:v', '-map', '1:a?'])
        
        if use_gpu_encode:
            cmd_encode.extend(['-c:v', 'h264_nvenc', '-pix_fmt', 'yuv420p', '-preset', 'p4', '-b:v', '8M'])
        else:
            cmd_encode.extend(['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '21'])
        
        cmd_encode.extend(['-c:a', 'aac', '-ac', '2'])
        cmd_encode.append(output_file)
        subprocess.run(cmd_encode, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        return True, None
    except subprocess.CalledProcessError as e:
        return False, str(e)
    finally:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

def run_ffmpeg(input_file, output_path, function_code, extra_params=None):
    if extra_params is None:
        extra_params = {}
    filename = os.path.basename(input_file)
    name, ext = os.path.splitext(filename)
    ffmpeg_bin = get_ffmpeg_path()
    if not ffmpeg_bin:
        return False, "FFmpeg binary not found."
    use_gpu = extra_params.get('use_gpu', False)
    
    if function_code == 11:
        rife_bin = get_rife_path()
        if not rife_bin: return False, "RIFE missing."
        output_file = os.path.join(output_path, f"{name}_rife_x2.mp4")
        return run_rife_pipeline(ffmpeg_bin, rife_bin, input_file, output_file, use_gpu_encode=use_gpu)

    cmd = [ffmpeg_bin, '-y']
    if use_gpu: cmd.extend(['-hwaccel', 'cuda'])
    cmd.extend(['-i', input_file])
    out_name = ""

    if function_code == 1:
        target_fps = extra_params.get('fps', 60)
        out_name = f"{name}_{target_fps}fps.mp4"
        cmd.extend(['-vf', f'minterpolate=fps={target_fps}:mi_mode=mci'])
        if use_gpu: cmd.extend(['-c:v', 'h264_nvenc', '-pix_fmt', 'yuv420p', '-preset', 'p4', '-b:v', '8M'])
        else: cmd.extend(['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '23'])
        cmd.extend(['-c:a', 'aac', '-ac', '2'])
    elif function_code == 2:
        fmt_code = extra_params.get('format_code', 1)
        if fmt_code == 1: 
            out_name = f"{name}.mp4"
            if use_gpu: cmd.extend(['-c:v', 'h264_nvenc', '-pix_fmt', 'yuv420p', '-preset', 'p4', '-qp', '23'])
            else: cmd.extend(['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '23'])
        elif fmt_code == 2: 
            out_name = f"{name}.mp4"
            if use_gpu: cmd.extend(['-c:v', 'hevc_nvenc', '-pix_fmt', 'yuv420p', '-preset', 'p4', '-qp', '25', '-tag:v', 'hvc1'])
            else: cmd.extend(['-c:v', 'libx265', '-pix_fmt', 'yuv420p', '-crf', '26', '-tag:v', 'hvc1'])
        elif fmt_code == 3: 
            out_name = f"{name}.mp4"
            if use_gpu: cmd.extend(['-c:v', 'av1_nvenc', '-pix_fmt', 'yuv420p', '-preset', 'p4', '-cq', '30'])
            else: cmd.extend(['-c:v', 'libsvtav1', '-pix_fmt', 'yuv420p', '-preset', '6', '-crf', '30'])
        elif fmt_code == 4: out_name = f"{name}.mkv"; cmd.extend(['-c:v', 'copy'])
        elif fmt_code == 5: out_name = f"{name}.mov"; cmd.extend(['-f', 'mov', '-c:v', 'libx264', '-pix_fmt', 'yuv420p'])
        elif fmt_code == 6: 
            out_name = f"{name}.gif"
            cmd.extend(['-filter_complex', "fps=15,scale=320:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse"])
        if fmt_code != 4 and fmt_code != 6: cmd.extend(['-c:a', 'aac', '-ac', '2'])
        elif fmt_code == 4: cmd.extend(['-c:a', 'copy'])
    elif function_code == 3:
        out_name = f"{name}.mp3"; cmd.extend(['-vn', '-acodec', 'libmp3lame', '-q:a', '2'])
    
    if not out_name: out_name = f"{name}_out{ext}"
    output_file = os.path.join(output_path, out_name)
    cmd.append(output_file)
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        return True, None
    except subprocess.CalledProcessError as e:
        return False, e.stderr.decode('utf-8', errors='ignore')

def main():
    try:
        from tqdm import tqdm
        has_tqdm = True
    except ImportError: has_tqdm = False
    lang_code = 'en'
    if len(sys.argv) > 1 and sys.argv[1] in ['tc', 'en']: lang_code = sys.argv[1]
    L = STRINGS.get(lang_code, STRINGS['en'])
    project_root = os.path.dirname(os.path.abspath(__file__))
    default_output_dir = os.path.join(project_root, 'output')
    
    check_and_setup_rife(L)
    has_rife = get_rife_path() is not None

    while True:
        time.sleep(0.5); clear_screen()
        print(L['welcome'])
        ff_path = get_ffmpeg_path()
        if not ff_path: sys.exit(1)
        print(f"Active FFMPEG: {ff_path}")
        print(f"Active RIFE:   {'Detected' if has_rife else 'Not Found'}")
        print("-" * 30)

        path_in = ""; fail_count = 0
        while True:
            path_in = input(L['enter_input_path']).strip().replace('"', '').replace("'", "")
            if os.path.exists(path_in): break
            fail_count += 1
            if fail_count > 5: sys.exit(1)
        
        path_out = input(L['enter_output_path']).strip().replace('"', '').replace("'", "")
        if not path_out: path_out = default_output_dir
        os.makedirs(path_out, exist_ok=True)

        print(f"\n{L['select_function']}")
        print(L['opt_1'])
        print(L['opt_1_ai'] if has_rife else L['opt_1_ai_disabled'])
        print(L['opt_2'])
        print(L['opt_3'])
        print(L['opt_exit'])

        choice = input(L['choice']).strip()
        if choice == '0': sys.exit(0)
        
        func_code = 0; extra_params = {}
        if choice == '1': func_code = 1
        elif choice == '2':
            if has_rife: func_code = 11
            else: print(L['invalid_choice']); input(L['press_enter']); continue
        elif choice == '3': func_code = 2
        elif choice == '4': func_code = 3
        else: print(L['invalid_choice']); input(L['press_enter']); continue

        if func_code in [1, 11, 2]:
            print(f"\n{L['select_hw']}")
            print(L['hw_cpu'])
            print(L['hw_gpu'])
            hw_c = input(L['choice']).strip()
            extra_params['use_gpu'] = (hw_c == '2')
        
        func_name = ""
        if func_code == 1:
            print(f"\n{L['select_fps']}")
            print(L['fps_24'])
            print(L['fps_30'])
            print(L['fps_60'])
            fps_c = input(L['choice']).strip()
            extra_params['fps'] = 24 if fps_c == '1' else 30 if fps_c == '2' else 60
            func_name = f"Interpolation (Classic) {extra_params['fps']}fps"
        elif func_code == 11: func_name = "AI Interpolation (RIFE) x2"
        elif func_code == 2:
            print(f"\n{L['select_format']}")
            print(L['fmt_mp4_h264'])
            print(L['fmt_mp4_h265'])
            print(L['fmt_mp4_av1'])
            print(L['fmt_mkv'])
            print(L['fmt_mov'])
            print(L['fmt_gif'])
            fmt_c = input(L['choice']).strip()
            extra_params['format_code'] = int(fmt_c) if fmt_c in ['1','2','3','4','5','6'] else 1
            fmt_labels = {1: 'MP4(H264)', 2: 'MP4(H265)', 3: 'MP4(AV1)', 4: 'MKV', 5: 'MOV', 6:'GIF'}
            func_name = f"Convert -> {fmt_labels[extra_params['format_code']]}"
        elif func_code == 3: func_name = "Extract Audio"

        print(L['confirm_settings'])
        print(L['input'].format(path_in)); print(L['output'].format(path_out))
        print(L['function'].format(func_name))
        print(L['hardware'].format("GPU" if extra_params.get('use_gpu') else "CPU"))
        if input(L['proceed']).lower() != 'y': continue

        files = get_files(path_in); success_count = 0; fail_count = 0
        print("\n")
        if has_tqdm:
            with tqdm(total=len(files), desc="Processing", unit="file") as pbar:
                for f in files:
                    ok, err = run_ffmpeg(f, path_out, func_code, extra_params)
                    if ok: success_count += 1
                    else: fail_count += 1; tqdm.write(f"[ERR] {os.path.basename(f)}: {err}")
                    pbar.update(1)
        else:
            for f in files:
                ok, err = run_ffmpeg(f, path_out, func_code, extra_params)
                if ok: success_count += 1
                else: fail_count += 1
        print(L['report_header']); print(L['total'].format(len(files)))
        print(L['success'].format(success_count)); print(L['failed'].format(fail_count))
        input(L['press_enter'])

if __name__ == "__main__":
    try: main()
    except KeyboardInterrupt: sys.exit(0)
    except Exception: import traceback; traceback.print_exc(); input("Press Enter to exit...")