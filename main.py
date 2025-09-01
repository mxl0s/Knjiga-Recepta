import csv
import os
import random
import json

DIR_PATH = os.path.dirname(os.path.realpath(__file__))
CSV_FOLDER = os.path.join(DIR_PATH, 'csv')

if not os.path.exists(CSV_FOLDER):
    os.makedirs(CSV_FOLDER)

KORISNICI_FILE = os.path.join(CSV_FOLDER, 'korisnici.csv')
RECEPTI_FILE = os.path.join(CSV_FOLDER, 'recepti.csv')
OCENE_FILE = os.path.join(CSV_FOLDER, 'ocene.csv')


def registracija_korisnika():
    korisnicko_ime = input("Unesite korisnicko ime: ")
    lozinka = input("Unesite lozinku: ")
    ime = input("Unesite ime: ")
    prezime = input("Unesite prezime: ")
    email = input("Unesite email: ")

    if os.path.exists(KORISNICI_FILE):
        with open(KORISNICI_FILE, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            for row in reader:
                if row and (row[0] == korisnicko_ime or row[4] == email):
                    print("Username ili email vec postoje.")
                    return

    with open(KORISNICI_FILE, mode='a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([korisnicko_ime, lozinka, ime, prezime, email])
    print("Registrovali ste se uspesno")

def prijava_korisnika():
    korisnicko_ime = input("Unesite korisnicko ime: ")
    lozinka = input("Unesite lozinku: ")

    if not os.path.exists(KORISNICI_FILE):
        print("Nema registrovanih korisnika")
        return None

    with open(KORISNICI_FILE, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.reader(file)
        for row in reader:
            if row and row[0] == korisnicko_ime and row[1] == lozinka:
                print(f"Prijava je uspela, prijavljeni ste kao: {row[2]} {row[3]}.")
                return korisnicko_ime

    print("Pogresni podaci uneti")
    return None


def generisi_sifru_recepta():
    slova = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ', k=3))
    brojevi = ''.join(random.choices('0123456789', k=3))
    return slova + brojevi


def dodaj_recept(prijavljeni_korisnik):
    if not prijavljeni_korisnik:
        print("Morate biti prijavljeni da dodate recept")
        return

    naziv = input("Unesite naziv recepta: ")
    kategorija = input("Unesite kategoriju recepta (namaz, preliv, sok, dzem...): ")
    sastojci = input("Unesite sastojke odvojene zarezima ").split(",")
    koraci = input("Unesite korake pripreme odvojene zarezima: ").split(",")
    sifra_recepta = generisi_sifru_recepta()

    with open(RECEPTI_FILE, mode='a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([sifra_recepta, prijavljeni_korisnik, naziv, kategorija, '|'.join(sastojci), '|'.join(koraci)])

    print("Recept dodat")


def pretrazi_recepte():
    kriterijum = input("Pretrazi recepte po nazivu (pritisni 1) ili po kategoriji (pritisni 2): ")

    if not os.path.exists(RECEPTI_FILE):
        print("Nema recepata.")
        return []

    with open(RECEPTI_FILE, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.reader(file)
        recepti = list(reader)

    filtrirani_recepti = []
    if kriterijum == '1':
        naziv = input("Unesite ime: ").lower()
        filtrirani_recepti = [r for r in recepti if naziv in r[2].lower()]
    elif kriterijum == '2':
        kategorija = input("Unesite kategoriju: ").lower()
        filtrirani_recepti = [r for r in recepti if kategorija == r[3].lower()]
    else:
        print("Greska.")
        return []

    if not filtrirani_recepti:
        print("Nema rezultata.")
        return []

    for i, recept in enumerate(filtrirani_recepti, 1):
        print(f"{i}. {recept[0]} - {recept[2]} ({recept[3]})")

    return filtrirani_recepti


def prikazi_recept():
    opcija = input("Unesite sifru recepta ili pritisnite 1 za pretragu: ").strip()

    if opcija == '1':
        filtrirani_recepti = pretrazi_recepte()
        if not filtrirani_recepti:
            return

        izbor = input("Unesite broj recepta za prikaz: ").strip()
        if not izbor.isdigit():
            print("Unesite broj recepta iz liste")
            return

        izbor = int(izbor) - 1

        if izbor < 0 or izbor >= len(filtrirani_recepti):
            print("Taj recept ne postoji")
            return

        recept = filtrirani_recepti[izbor]
    else:
        if not os.path.exists(RECEPTI_FILE):
            print("Nema dostupnih recepata.")
            return

        with open(RECEPTI_FILE, mode='r', newline='', encoding='utf-8') as file:
            recepti = list(csv.reader(file))

        recept = next((r for r in recepti if r[0] == opcija), None)
        if not recept:
            print("Ne postoji recept sa tom sifrom")
            return

    print("\n--- Recept ---")
    print(f"Sifra: {recept[0]}")
    print(f"Naziv: {recept[2]}")
    print(f"Kategorija: {recept[3]}")
    print(f"Sastojci: {recept[4].replace('|', ', ')}")
    print(f"Koraci: {recept[5].replace('|', ', ')}")

    if os.path.exists(OCENE_FILE):
        with open(OCENE_FILE, mode='r', newline='', encoding='utf-8') as file:
            ocene = list(csv.reader(file))

        komentari = [o for o in ocene if o[0] == recept[0]]

        if komentari:
            print("\n--- Komentari ---")
            for komentar in komentari:
                korisnicko_ime = komentar[1]
                ocena = komentar[2]
                komentar_text = komentar[3]
                print(f"{korisnicko_ime} ({ocena}): {komentar_text}" if komentar_text else f"{korisnicko_ime} ({ocena})")

            ocene_brojevi = [int(komentar[2]) for komentar in komentari if komentar[2].isdigit()]
            if ocene_brojevi:
                print(f"Prosecna ocena: {sum(ocene_brojevi) / len(ocene_brojevi):.2f}")
            else:
                print("Nema ocena")
        else:
            print("Nema komentara")


def ocenjuj_recept(prijavljeni_korisnik):
    if not prijavljeni_korisnik:
        print("Niste prijavljeni, morate se prijaviti da bi ocenili recept")
        return

    sifra_recepta = input("Unesite sifru recepta: ")
    ocena = input("Unesite ocenu (1-5) ")

    if not ocena.isdigit() or not 1 <= int(ocena) <= 5:
        print("Ocena mora biti u rasponu 1 i 5.")
        return

    komentar = input("Unesite komentar (nije obavezno): ")

    if not os.path.exists(OCENE_FILE):
        with open(OCENE_FILE, mode='a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(["Sifra", "Korisnik", "Ocena", "Komentar"])

    with open(OCENE_FILE, mode='a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([sifra_recepta, prijavljeni_korisnik, ocena, komentar])

    print("Uspesno ste dodali ocenu i komentarisali ako ste uneli komentar")


def stampaj_recept():
    opcija = input("Unesite sifru recepta ili pritisnite 1 za pretragu: ").strip()

    if not os.path.exists(RECEPTI_FILE):
        print("Nema dostupnih recepata")
        return

    with open(RECEPTI_FILE, mode='r', newline='', encoding='utf-8') as file:
        recepti = list(csv.reader(file))

    if opcija == '1':
        naziv = input("Unesite ime: ").lower()
        filtrirani_recepti = [r for r in recepti if naziv in r[2].lower()]
        
        if not filtrirani_recepti:
            print("Nema recepata")
            return
        
        for i, r in enumerate(filtrirani_recepti, start=1):
            print(f"{i}. {r[2]}")
        
        izbor = input("Unesite broj recepta za stampanje: ").strip()
        if not izbor.isdigit():
            print("Unesite broj recepta iz liste")
            return

        izbor = int(izbor) - 1

        if izbor < 0 or izbor >= len(filtrirani_recepti):
            print("Recept ne postoji")
            return

        recept = filtrirani_recepti[izbor]
    else:
        recept = next((r for r in recepti if r[0] == opcija), None)
        if not recept:
            print("Sifra za recept ne postoji")
            return

    naziv_fajla = f"{recept[0]}-{recept[2]}"

    file_path = os.path.join(DIR_PATH, f"{naziv_fajla}")

    format_fajla = input("Izaberite format (txt, csv, json): ").lower()

    if format_fajla == 'txt':
        with open(f"{file_path}.txt", 'w', encoding='utf-8') as file:
            file.write(f"Sifra: {recept[0]}\n")
            file.write(f"Naziv: {recept[2]}\n")
            file.write(f"Kategorija: {recept[3]}\n")
            file.write(f"Sastojci: {recept[4].replace('|', ', ')}\n")
            file.write(f"Koraci: {recept[5].replace('|', ', ')}\n")
        print(f"Recept je sacuvan kao {file_path}.txt")
    
    elif format_fajla == 'csv':
        with open(f"{file_path}.csv", 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(["Sifra", "Naziv", "Kategorija", "Sastojci", "Koraci"])
            writer.writerow(recept)
        print(f"Recept je sacuvan kao {file_path}.csv")

    elif format_fajla == 'json':
        with open(f"{file_path}.json", 'w', encoding='utf-8') as file:
            json.dump({
                "sifra": recept[0],
                "naziv": recept[2],
                "kategorija": recept[3],
                "sastojci": recept[4],
                "koraci": recept[5]
            }, file, ensure_ascii=False, indent=4)
        print(f"Recept je sacuvan kao {file_path}.json")
    
    else:
        print("Unesite validan format")



def obrisi_recept(prijavljeni_korisnik):
    if not prijavljeni_korisnik:
        print("Prijavite se na vas nalog da obrisete recept")
        return

    with open(RECEPTI_FILE, mode='r', newline='', encoding='utf-8') as file:
        recepti = list(csv.reader(file))

    korisnikovi_recepti = [r for r in recepti if r[1] == prijavljeni_korisnik]

    if not korisnikovi_recepti:
        print("Nemate recepata za brisanje.")
        return

    for i, recept in enumerate(korisnikovi_recepti, 1):
        print(f"{i}. {recept[0]} - {recept[2]} ({recept[3]})")

    izbor = input("Unesite broj recepta koji zelite obrisati: ")

    try:
        izbor = int(izbor) - 1
    except ValueError:
        print("Nije dobar unos")
        return

    if izbor < 0 or izbor >= len(korisnikovi_recepti):
        print("Nije dobar izbor")
        return

    sifra_recepta = korisnikovi_recepti[izbor][0]

    recepti = [r for r in recepti if r[0] != sifra_recepta]

    with open(RECEPTI_FILE, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerows(recepti)

    if os.path.exists(OCENE_FILE):
        with open(OCENE_FILE, mode='r', newline='', encoding='utf-8') as file:
            ocene = list(csv.reader(file))

        ocene = [o for o in ocene if o[0] != sifra_recepta]

        with open(OCENE_FILE, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerows(ocene)

    print("Recept je uspesno obrisan")


def glavni_meni():
    prijavljeni_korisnik = None

    while True:
        print("\n--- Projekat knjiga recepata, 2024271029 ---")
        print("1. Prijavi se")
        print("2. Registruj se")
        print("3. Dodaj recept")
        print("4. Pretraga recepta")
        print("5. Prikaz recepta")
        print("6. Štampaj recept")
        print("7. Napisi ocenu za recept")
        print("8. Brisanje recepta")
        print("9. Izlaz")

        izbor = input("Izaberite opciju: ")

        if izbor == '1':
            prijavljeni_korisnik = prijava_korisnika()
        elif izbor == '2':
            registracija_korisnika()
        elif izbor == '3':
            dodaj_recept(prijavljeni_korisnik)
        elif izbor == '4':
            pretrazi_recepte()
        elif izbor == '5':
            prikazi_recept()
        elif izbor == '6':
            stampaj_recept()
        elif izbor == '7':
            ocenjuj_recept(prijavljeni_korisnik)
        elif izbor == '8':
            obrisi_recept(prijavljeni_korisnik)
        elif izbor == '9':
            print("Izlaz iz aplikacija")
            break
        else:
            print("Nije validan izbor, unesite opet brojku")

if __name__ == '__main__':
    glavni_meni()