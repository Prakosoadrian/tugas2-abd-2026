
import requests
from pathlib import Path
import time

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://d37ci6vzuryxchx.cloudfront.net/trip-data"
YEAR = 2024


def download_dataset():
    session = requests.Session()

    for month in range(1, 13):
        filename = f"yellow_tripdata_{YEAR}-{month:02d}.parquet"
        url = f"{BASE_URL}/{filename}"
        output_path = DATA_DIR / filename

        if output_path.exists() and output_path.stat().st_size > 0:
            print(f"[SKIP] {filename} sudah tersedia")
            continue

        print(f"\n[DOWNLOAD] {filename}")
        temp_path = output_path.with_suffix(".parquet.part")

        try:
            with session.get(
                url,
                stream=True,
                timeout=(30, 180)
            ) as response:

                response.raise_for_status()
                total_size = int(
                    response.headers.get("content-length", 0)
                )
                downloaded = 0

                with open(temp_path, "wb") as file:
                    for chunk in response.iter_content(
                        chunk_size=1024 * 1024
                    ):
                        if chunk:
                            file.write(chunk)
                            downloaded += len(chunk)

                            if total_size:
                                progress = downloaded / total_size * 100
                                print(
                                    f"\rProgress: {progress:.2f}%",
                                    end=""
                                )

                if total_size and downloaded != total_size:
                    raise ValueError("Ukuran file tidak sesuai")

                if downloaded == 0:
                    raise ValueError("File kosong")

                temp_path.replace(output_path)
                print(f"\n[BERHASIL] {filename}")

        except Exception as error:
            print(f"\n[GAGAL] {filename}: {error}")

            if temp_path.exists():
                temp_path.unlink()

        time.sleep(1)

    session.close()
    print("\nProses download selesai.")
    print(f"Lokasi dataset: {DATA_DIR}")


if __name__ == "__main__":
    download_dataset()

