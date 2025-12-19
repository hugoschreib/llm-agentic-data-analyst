import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
from contextlib import redirect_stdout
from app.tools.data_processing import get_dataset_info, get_column_stats, perform_group_by, generate_plot

def execute_python_code(code: str, file_path: str = ""):

    print("--- START PYTHON EXECUTION ---")
    def mock_show():
        print("DEBUG: plt.show() called (mocked)")
        pass

    local_vars = {
        "pd": pd,
        "plt": plt,
        "sns": sns,
        "file_path": file_path,
        "get_dataset_info": get_dataset_info,
        "get_column_stats": get_column_stats,
        "perform_group_by": perform_group_by,
        "generate_plot": generate_plot
    }

    stdout_capture = io.StringIO()

    plt.close('all')
    error = None
    images = []
    try:
        with redirect_stdout(stdout_capture):
            clean_code = code.replace("```python", "").replace("```", "").strip()
            plt.show = mock_show

            print("DEBUG: Executing code...")
            exec(clean_code, {}, local_vars)
            print("DEBUG: Execution finished.")

        fignums = plt.get_fignums()
        print(f"DEBUG: Found {len(fignums)} figures: {fignums}")

        if fignums:
            for i in fignums:
                plt.figure(i)
                buf = io.BytesIO()
                plt.savefig(buf, format='png', bbox_inches='tight')
                buf.seek(0)
                img_str = base64.b64encode(buf.read()).decode('utf-8')
                images.append(img_str)
                print(f"DEBUG: Captured image from figure {i}, size: {len(img_str)} chars")
            plt.close('all')
        else:
            print("DEBUG: No figures found to capture.")

    except Exception as e:
        print(f"DEBUG: Exception during execution: {e}")
        error = str(e)
        if plt.get_fignums():
            print("DEBUG: Attempting to capture figures after error...")
            for i in plt.get_fignums():
                plt.figure(i)
                buf = io.BytesIO()
                plt.savefig(buf, format='png', bbox_inches='tight')
                buf.seek(0)
                img_str = base64.b64encode(buf.read()).decode('utf-8')
                images.append(img_str)
            plt.close('all')

    print(f"--- END PYTHON EXECUTION. Captured {len(images)} images. ---")
    return {
        "output": stdout_capture.getvalue(),
        "error": error,
        "images": images
    }
