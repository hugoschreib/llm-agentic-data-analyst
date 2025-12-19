import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import base64

def get_dataset_info(file_path: str) -> dict:
    try:
        df = pd.read_csv(file_path)
        info = {
            "shape": df.shape,
            "columns": df.columns.tolist(),
            "dtypes": {k: str(v) for k, v in df.dtypes.items()},
            "missing_values": df.isnull().sum().to_dict(),
            "head": df.head(3).to_dict(orient='records')
        }
        return info
    except Exception as e:
        return {"error": str(e)}

def get_column_stats(file_path: str, column: str) -> dict:
    try:
        df = pd.read_csv(file_path)
        if column not in df.columns:
            return {"error": f"Column '{column}' not found."}

        col_data = df[column]
        stats = {
            "dtype": str(col_data.dtype),
            "count": int(col_data.count()),
            "nunique": int(col_data.nunique()),
            "unique_values_sample": col_data.unique()[:10].tolist()
        }

        if pd.api.types.is_numeric_dtype(col_data):
            stats.update({
                "mean": float(col_data.mean()),
                "median": float(col_data.median()),
                "min": float(col_data.min()),
                "max": float(col_data.max()),
                "std": float(col_data.std())
            })

        return stats
    except Exception as e:
        return {"error": str(e)}

def perform_group_by(file_path: str, group_col: str | list[str], agg_col: str, operation: str = 'sum') -> dict:
    try:
        df = pd.read_csv(file_path)

        cols_to_check = [agg_col]
        if isinstance(group_col, str):
            cols_to_check.append(group_col)
        elif isinstance(group_col, list):
            cols_to_check.extend(group_col)

        missing = [c for c in cols_to_check if c not in df.columns]
        if missing:
            return {"error": f"Columns not found: {missing}"}

        grouped = df.groupby(group_col)[agg_col]

        if operation == 'sum':
            res = grouped.sum()
        elif operation == 'mean':
            res = grouped.mean()
        elif operation == 'max':
            res = grouped.max()
        elif operation == 'min':
            res = grouped.min()
        elif operation == 'count':
            res = grouped.count()
        else:
            return {"error": f"Unknown operation: {operation}"}

        result_dict = res.to_dict()
        if isinstance(group_col, list) and len(group_col) > 1:
            return {str(k): v for k, v in result_dict.items()}

        return result_dict
    except Exception as e:
        return {"error": str(e)}

def generate_plot(file_path: str, plot_type: str, x_col: str, y_col: str = "") -> dict:

    try:
        df = pd.read_csv(file_path)
        plt.figure(figsize=(10, 6))

        if plot_type == 'bar':
            if y_col:
                data = df.groupby(x_col)[y_col].sum().reset_index()
                plt.bar(data[x_col], data[y_col])
                plt.xlabel(x_col)
                plt.ylabel(y_col)
            else:
                df[x_col].value_counts().plot(kind='bar')

        elif plot_type == 'line':
            if y_col:
                data = df.sort_values(by=x_col)
                plt.plot(data[x_col], data[y_col])
                plt.xlabel(x_col)
                plt.ylabel(y_col)

        elif plot_type == 'scatter':
            if not y_col: return {"error": "y_col required for scatter"}
            plt.scatter(df[x_col], df[y_col])
            plt.xlabel(x_col)
            plt.ylabel(y_col)

        elif plot_type == 'hist':
            plt.hist(df[x_col], bins=20)
            plt.xlabel(x_col)

        elif plot_type == 'box':
            if y_col:
                df.boxplot(column=y_col, by=x_col)
            else:
                df.boxplot(column=x_col)

        plt.title(f"{plot_type.capitalize()} Plot of {x_col}" + (f" vs {y_col}" if y_col else ""))
        plt.tight_layout()

        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        img_str = base64.b64encode(buf.read()).decode('utf-8')
        plt.close()

        return {"image": img_str}

    except Exception as e:
        return {"error": str(e)}
