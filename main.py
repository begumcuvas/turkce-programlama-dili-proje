import sys
from interpreter import run_cuvasca

def main():
    if len(sys.argv) < 2:
        print("Kullanım: python main.py <dosya_adi.cvs>")
        sys.exit(1)
        
    filename = sys.argv[1]
    
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            kod = file.read()
            run_cuvasca(kod)
    except FileNotFoundError:
        print(f"Hata: '{filename}' bulunamadı.")
    except Exception as e:
        print(f"Beklenmeyen Hata: {str(e)}")

if __name__ == '__main__':
    main()
