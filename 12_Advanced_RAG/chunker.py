



"""
when cs=200 fixed we can think like window size is 200 ol=50 think text =1000 
s=0 e=200

s=150 e still 200
s=150 end=s+cs=150+200=350
s=


"""
def create_chunks(text,source,chunk_size=200,overlap=50):

    words=text.split()
    chunks=[]

    start=0
    id=0

    while start<len(words):
        end=start+chunk_size

        chunk_text=" ".join(words[start:end])

        chunks.append({"text":chunk_text, "source":source,"chunk_id":id})

        id+=1
        start+=chunk_size-overlap
    return chunks


