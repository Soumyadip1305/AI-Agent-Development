from pathlib import Path
from advanced_rag import *
from generator import *


BASE_DIR = Path(__file__).resolve().parent        # .../Day12
ROOT_DIR = Path(__file__).resolve().parent.parent # .../AI-Agent...
DOCUMENT_PATH = ROOT_DIR / "documents" / "python.txt"

def main():
    text=DOCUMENT_PATH.read_text(encoding='utf-8')
    print("Building RAG knowledge base...")

    build_rag(text,DOCUMENT_PATH.name)

    print("Advance RAG is ready.")

    while True:
        query=input("\nYou: ").strip()
        if query.lower() in {
            "exit","quit","QUIT","Quit","Exit"
        }:
            break

        results=retriv(query,top_k=5)

        print("Retrived Sources")

        for result in results:
            print( 
                f"- "
                f"{result['source']} "
                f"(chunk "
                f"{result['chunk_id']})"
                )
        answer=generate_ans(query,results)
        print("\nRAG: ")
        print(answer)

if __name__=="__main__":
    main()

