
import nltk
from nltk.tokenize import sent_tokenize

try:
    nltk.data.find("tokenizers/punkt")
    nltk.data.find("tokenizers/punkt_tab")
except:
    nltk.download("punkt")
    nltk.download("punkt_tab")

class TextChunker:
    def chunk(self,text,size=1000):
        sentences=sent_tokenize(text)
        chunks=[]
        current=""
        idx=0
        for s in sentences:
            if len(current)+len(s)>size:
                chunks.append({"index":idx,"text":current})
                current=s
                idx+=1
            else:
                current+=" "+s
        if current:
            chunks.append({"index":idx,"text":current})
        return chunks
