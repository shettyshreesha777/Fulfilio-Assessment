import os
import pandas as pd
import csv
from io import StringIO, TextIOWrapper
from utils.progress_tracker import ProgressTracker
from schemas import ProductCreate
from crud import upsert_product_by_sku


def process_csv_stream(db, file_path, task_id):
    tracker = ProgressTracker(task_id)
    total_processed = 0
    failed = 0
    batch = []

    file_ext = os.path.splitext(file_path)[-1].lower()

    try:
        if file_ext == ".csv":
            df = pd.read_csv(file_path)
        elif file_ext in [".xls", ".xlsx"]:
            df = pd.read_excel(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
    except Exception as e:
        print(f"[Task {task_id}] Failed to read file: {e}")
        tracker.update_progress(total_processed, failed)
        return {"processed": 0, "failed": 0}

    for _, row in df.iterrows():
        sku = str(row.get("sku") or row.get("SKU") or row.get("Sku") or "").strip()
        if not sku:
            failed += 1
            continue

        try:
            product = ProductCreate(
                sku=sku,
                name=str(row.get("name", ""))[:255],
                description=str(row.get("description", "")),
                price=float(row.get("price") or 0.0),
                active=True,
            )
            batch.append(product)
        except Exception as e:
            failed += 1
            continue

        if len(batch) >= 100:
            for p in batch:
                upsert_product_by_sku(db, p)
            total_processed += len(batch)
            batch = []
            tracker.update_progress(total_processed, failed)

    # flush remaining
    if batch:
        for p in batch:
            upsert_product_by_sku(db, p)
        total_processed += len(batch)
        tracker.update_progress(total_processed, failed)

    print(f"[Task {task_id}] Import complete — processed={total_processed}, failed={failed}")
    return {"processed": total_processed, "failed": failed}
