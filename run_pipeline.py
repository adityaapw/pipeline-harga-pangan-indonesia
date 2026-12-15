from src import bps_inflasi, bapanas
import buat_grafik

if __name__ == "__main__":
    bps_inflasi.run()
    bapanas.run()
    buat_grafik.main()
    print("\nSemua pipeline selesai.")