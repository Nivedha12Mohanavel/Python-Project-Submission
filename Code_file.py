import requests
import pandas as pd
import random
import csv

# -------------------- 1. DATA COLLECTION (API) --------------------
def fetch_data():

    url = "https://openlibrary.org/subjects/love.json?limit=50"
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        data = res.json()
    except requests.exceptions.RequestException as e:
        print(f"Network Error while fetching data: {e}")
        return pd.DataFrame()

    books = []
    for work in data.get('works', []):
        title = work.get('title', 'N/A')
        author = ", ".join([a['name'] for a in work.get('authors', [])]) if work.get('authors') else 'Unknown'
        genres = ", ".join(work.get('subject', [])) if work.get('subject') else 'Unknown'
        year = work.get('first_publish_year', 'N/A')
        popularity = work.get('edition_count', 'N/A')
        ranking = work.get('cover_id', 'N/A')
        books.append([title, author, genres, year, popularity, ranking])

    # Save to CSV
    with open('books_data.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Title', 'Author', 'Genre', 'Year', 'Popularity', 'Ranking'])
        writer.writerows(books)

    print("Data successfully fetched and saved to books_data.csv")
    return pd.DataFrame(books, columns=['Title', 'Author', 'Genre', 'Year', 'Popularity', 'Ranking'])


# -------------------- 2. DATA PROCESSING (Pandas) --------------------
def process_data(df):

    df.drop_duplicates(inplace=True)
    df.fillna('Unknown', inplace=True)
    return df


# -------------------- 3. USER INTERACTION --------------------
def filter_books(df, genre=None, min_popularity=None, year=None):

    filtered = df
    if genre:
        filtered = filtered[filtered['Genre'].str.contains(genre, case=False, na=False)]
    if min_popularity:
        filtered = filtered[pd.to_numeric(filtered['Popularity'], errors='coerce').fillna(0) >= min_popularity]
    if year:
        filtered = filtered[filtered['Year'] == year]
    return filtered


def random_book_suggestion(df, genre=None):

    subset = df[df['Genre'].str.contains(genre, case=False, na=False)] if genre else df
    if subset.empty:
        return {"Message": "No books found for this genre."}
    return subset.sample(1).to_dict(orient='records')[0]


# -------------------- 4. ERROR HANDLING & MAIN FLOW --------------------
def main():
    df = fetch_data()
    if df.empty:
        return

    df = process_data(df)

    while True:
        try:
            print("\n--- Book Recommendation System ---")
            print("1. Filter Books")
            print("2. Get Random Book Suggestion")
            print("3. Exit Option")

            choice = input("Enter your choice (1/2/3): ").strip()

            if choice == '1':
                genre = input("Enter genre: ").strip()
                min_popularity = input("Enter minimum popularity: ").strip()
                year = input("Enter publication year: ").strip()

                min_popularity = int(min_popularity) if min_popularity.isdigit() else None
                filtered_df = filter_books(df, genre if genre else None, min_popularity, year if year else None)

                if filtered_df.empty:
                    print("No books found matching your criteria.")
                else:
                    print(filtered_df[['Title', 'Author', 'Year', 'Popularity']])

            elif choice == '2':
                genre = input("Enter genre for random suggestion: ").strip()
                suggestion = random_book_suggestion(df, genre if genre else None)
                print("\nRandom Book Suggestion:")
                for key, value in suggestion.items():
                    print(f"{key}: {value}")

            elif choice == '3':
                print("Goodbye!")
                break

            else:
                print("Invalid choice. Please enter 1, 2, or 3.")

        except ValueError as ve:
            print(f"Input Error: {ve}")
        except Exception as e:
            print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()