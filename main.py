import os
import sys
import subprocess
import glob
import time
import shutil

ERROR_LOG_LINES = 10

STRINGS = {
    'en': {
        'welcome': "=== FFmpeg Batch Processor (AIGC Tools v1.3) ===",
        'enter_input_path': "Enter Input Path (File or Folder): ",
        'enter_output_path': "Enter Output Path (Default: Project 'output' folder): ",
        'invalid_path': "Invalid path. Please try again.",
        'select_function': "Select Function:",
        'opt_1': "1. Interpolation (Change FPS)",
        'opt_2': "2. Convert / Transcode",
        'opt_3': "3. Extract Audio (MP3)",
        'opt_exit': "0. Exit",
        'choice': "Enter choice: ",
        'invalid_choice': "Invalid choice.",
        'press_enter': "Press Enter to continue...",
        'select_fps': "Select Target FPS:",
        'fps_24': "1. 24 fps",
        'fps_30': "2. 30 fps",
        'fps_60': "3. 60 fps",
        'select_format': "Select Output Format:",
        'fmt_mp4_h264': "1. MP4 (H.264) - Universal (Fixed for MOV)",
        'fmt_mp4_h265': "2. MP4 (H.265/HEVC) - High Compression",
        'fmt_mp4_av1': "3. MP4 (AV1) - Next Gen (Requires RTX 40+ for GPU)",
        'fmt_mkv': "4. MKV (Copy Stream)",
        'fmt_mov': "5. MOV (ProRes/H.264)",
        'fmt_gif': "6. High Quality GIF",
        'select_hw': "Select Hardware Acceleration:",
        'hw_cpu': "1. CPU (Quality/Slow/Compatible)",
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
        'failed': "Failed:      {}"
    },
    'tc': {
        'welcome': "=== FFmpeg 批次處理工具 (AIGC Tools v1.3) ===",
        'enter_input_path': "請輸入來源路徑 (檔案或資料夾): ",
        'enter_output_path': "請輸入輸出路徑 (預設: 專案 output 資料夾): ",
        'invalid_path': "路徑無效，請重試。",
        'select_function': "請選擇功能:",
        'opt_1': "1. 補幀/更改幀率 (Interpolation)",
        'opt_2': "2. 轉檔/編碼 (Convert)",
        'opt_3': "3. 提取音訊 (Extract Audio)",
        'opt_exit': "0. 離開",
        'choice': "請輸入選項: ",
        'invalid_choice': "選項無效。",
        'press_enter': "按 Enter 鍵繼續...",
        'select_fps': "選擇目標 FPS:",
        'fps_24': "1. 24 fps (電影感)",
        'fps_30': "2. 30 fps (標準)",
        'fps_60': "3. 60 fps (流暢)",
        'select_format': "選擇輸出格式:",
        'fmt_mp4_h264': "1. MP4 (H.264) - 通用性最高 (已修復MOV問題)",
        'fmt_mp4_h265': "2. MP4 (H.265/HEVC) - 高壓縮率",
        'fmt_mp4_av1': "3. MP4 (AV1) - 新世代編碼 (GPU需 RTX 40系以上)",
        'fmt_mkv': "4. MKV (無損封裝)",
        'fmt_mov': "5. MOV (通用/ProRes)",
        'fmt_gif': "6. 高畫質 GIF",
        'select_hw': "選擇運算硬體:",
        'hw_cpu': "1. CPU (畫質優/相容性高/慢)",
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
        'failed': "失敗:     {}"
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
        return venv_ffmpeg, "User Provided (Venv)"
    
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe(), "Auto-Managed (imageio-ffmpeg)"
    except ImportError:
        pass

    if shutil.which('ffmpeg'):
        return 'ffmpeg', "System Default"
    
    return None, "Not Found"

def run_ffmpeg(input_file, output_path, function_code, extra_params=None):
    filename = os.path.basename(input_file)
    name, ext = os.path.splitext(filename)
    
    ffmpeg_bin, source_type = get_ffmpeg_path()
    if not ffmpeg_bin:
        return False, "FFmpeg binary not found."

    use_gpu = extra_params.get('use_gpu', False)
    
    cmd = [ffmpeg_bin, '-y']
    if use_gpu:
        cmd.extend(['-hwaccel', 'cuda'])
        
    cmd.extend(['-i', input_file])

    out_name = ""

    if function_code == 1:
        target_fps = extra_params.get('fps', 60)
        out_name = f"{name}_{target_fps}fps.mp4"
        
        vf_filter = f'minterpolate=fps={target_fps}:mi_mode=mci'
        cmd.extend(['-vf', vf_filter])
        
        if use_gpu:
            cmd.extend(['-c:v', 'h264_nvenc', '-pix_fmt', 'yuv420p', '-preset', 'p4', '-b:v', '8M'])
        else:
            cmd.extend(['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '23'])
            
        cmd.extend(['-c:a', 'aac', '-ac', '2'])


    elif function_code == 2:
        fmt_code = extra_params.get('format_code', 1)
        
        if fmt_code == 1: # MP4 H264
            out_name = f"{name}.mp4"
            if use_gpu:
                cmd.extend(['-c:v', 'h264_nvenc', '-pix_fmt', 'yuv420p', '-preset', 'p4', '-qp', '23'])
            else:
                cmd.extend(['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '23'])
            cmd.extend(['-c:a', 'aac', '-ac', '2'])

        elif fmt_code == 2: # MP4 H265
            out_name = f"{name}.mp4"
            if use_gpu:
                cmd.extend(['-c:v', 'hevc_nvenc', '-pix_fmt', 'yuv420p', '-preset', 'p4', '-qp', '25', '-tag:v', 'hvc1'])
            else:
                cmd.extend(['-c:v', 'libx265', '-pix_fmt', 'yuv420p', '-crf', '26', '-tag:v', 'hvc1'])
            cmd.extend(['-c:a', 'aac', '-ac', '2'])

        elif fmt_code == 3: # MP4 AV1
            out_name = f"{name}.mp4"
            if use_gpu:
                cmd.extend(['-c:v', 'av1_nvenc', '-pix_fmt', 'yuv420p', '-preset', 'p4', '-cq', '30'])
            else:
                cmd.extend(['-c:v', 'libsvtav1', '-pix_fmt', 'yuv420p', '-preset', '6', '-crf', '30'])
            cmd.extend(['-c:a', 'aac', '-ac', '2'])

        elif fmt_code == 4: # MKV
            out_name = f"{name}.mkv"
            cmd.extend(['-c:v', 'copy', '-c:a', 'copy'])

        elif fmt_code == 5: # MOV
            out_name = f"{name}.mov"
            cmd.extend(['-f', 'mov', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ac', '2'])

        elif fmt_code == 6: # GIF
            out_name = f"{name}.gif"
            fc = f"fps=15,scale=320:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse"
            cmd.extend(['-filter_complex', fc])
            

    elif function_code == 3:
        out_name = f"{name}.mp3"
        cmd.extend(['-vn', '-acodec', 'libmp3lame', '-q:a', '2'])
    
    if not out_name:
         out_name = f"{name}_out{ext}"

    output_file = os.path.join(output_path, out_name)
    cmd.append(output_file)
    
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        return True, None
    except subprocess.CalledProcessError as e:
        err_msg = e.stderr.decode('utf-8', errors='ignore')
        return False, err_msg

def main():
    try:
        from tqdm import tqdm
        has_tqdm = True
    except ImportError:
        has_tqdm = False
        print("Warning: 'tqdm' not found. Progress bar disabled.")

    lang_code = 'en'
    if len(sys.argv) > 1 and sys.argv[1] in ['tc', 'en']:
        lang_code = sys.argv[1]

    L = STRINGS.get(lang_code, STRINGS['en'])
    
    project_root = os.path.dirname(os.path.abspath(__file__))
    default_output_dir = os.path.join(project_root, 'output')

    while True:
        time.sleep(0.5) 
        clear_screen()
        print(L['welcome'])
        
        ff_path, source = get_ffmpeg_path()
        if not ff_path:
            print("\n[CRITICAL ERROR] FFmpeg not found!")
            print("Please run: pip install static-ffmpeg")
            input("Press Enter to exit...")
            sys.exit(1)

        print(f"Active FFMPEG: {source}")
        print("-" * 30)

        # 1. Input
        fail_safe_count = 0
        path_in = ""
        while True:
            try:
                path_in = input(L['enter_input_path']).strip()
            except EOFError: sys.exit(1)
            path_in = path_in.replace('"', '').replace("'", "")
            
            if not path_in:
                fail_safe_count += 1
                if fail_safe_count > 5: sys.exit(1)
            else:
                if os.path.exists(path_in): break
                print(L['invalid_path'])

        while True:
            path_out = input(L['enter_output_path']).strip()
            path_out = path_out.replace('"', '').replace("'", "")
            
            if not path_out:
                 path_out = default_output_dir
            
            try:
                os.makedirs(path_out, exist_ok=True)
                break
            except: print(L['invalid_path'])

        # 3. Function
        print(f"\n{L['select_function']}")
        print(L['opt_1'])
        print(L['opt_2'])
        print(L['opt_3'])
        print(L['opt_exit'])

        choice = input(L['choice']).strip()
        if choice == '0': sys.exit(0)
        
        if choice not in ['1', '2', '3']:
            continue
        
        func_code = int(choice)
        func_name = ""
        extra_params = {}

        # 4. Hardware
        use_gpu = False
        if func_code in [1, 2]:
            print(f"\n{L['select_hw']}")
            print(L['hw_cpu'])
            print(L['hw_gpu'])
            hw_c = input(L['choice']).strip()
            if hw_c == '2':
                use_gpu = True
                extra_params['use_gpu'] = True
            else:
                extra_params['use_gpu'] = False
        
        hw_label = "GPU (NVENC)" if use_gpu else "CPU"

        if func_code == 1:
            print(f"\n{L['select_fps']}")
            print(L['fps_24'])
            print(L['fps_30'])
            print(L['fps_60'])
            fps_c = input(L['choice']).strip()
            if fps_c == '1': extra_params['fps'] = 24
            elif fps_c == '2': extra_params['fps'] = 30
            else: extra_params['fps'] = 60
            func_name = f"{L['opt_1'].split(' (')[0]} ({extra_params['fps']} fps)"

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
            func_name = f"{L['opt_2'].split(' (')[0]} -> {fmt_labels[extra_params['format_code']]}"

        elif func_code == 3:
            func_name = L['opt_3']
            hw_label = "CPU (Audio)"

        # 5. Confirm
        print(L['confirm_settings'])
        print(L['input'].format(path_in))
        print(L['output'].format(path_out))
        print(L['function'].format(func_name))
        print(L['hardware'].format(hw_label))
        
        if input(L['proceed']).lower() != 'y': continue

        # 6. Run
        files = get_files(path_in)
        success_count = 0
        fail_count = 0
        
        print("\n")
        
        if has_tqdm:
            with tqdm(total=len(files), desc="Processing", unit="file") as pbar:
                for f in files:
                    pbar.set_description(f"Proc: {os.path.basename(f)[:10]}...")
                    ok, err = run_ffmpeg(f, path_out, func_code, extra_params)
                    if ok:
                        success_count += 1
                    else:
                        fail_count += 1
                        tqdm.write(f"\n[ERROR] {os.path.basename(f)} failed:")
                        if err:
                            last_lines = '\n'.join(err.split('\n')[-ERROR_LOG_LINES:])
                            tqdm.write(f"{last_lines}\n")
                    pbar.update(1)
        else:
            for i, f in enumerate(files):
                print(f"[{i+1}/{len(files)}] Processing {os.path.basename(f)}...")
                ok, err = run_ffmpeg(f, path_out, func_code, extra_params)
                if ok:
                    success_count += 1
                else:
                    fail_count += 1
                    print(f"\n[ERROR] {os.path.basename(f)} failed:")
                    if err:
                        print('\n'.join(err.split('\n')[-ERROR_LOG_LINES:]))

        print(L['report_header'])
        print(L['total'].format(len(files)))
        print(L['success'].format(success_count))
        print(L['failed'].format(fail_count))
        
        input(L['press_enter'])

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
    except Exception:
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")