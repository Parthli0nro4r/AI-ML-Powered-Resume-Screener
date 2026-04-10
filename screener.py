from sentence_transformers import SentenceTransformer, util
from .parser import extract_text_from_pdf, extract_text_from_docx
from .preprocess import preprocess
import os
import glob

model = SentenceTransformer('all-MiniLM-L6-v2', device='cpu')



def load_resumes(resume_folder):
    texts = []
    names = []
    for file_path in glob.glob(os.path.join(resume_folder, "*")):
        if file_path.endswith('.pdf'):
            text = extract_text_from_pdf(file_path)
        elif file_path.endswith('.docx'):
            text = extract_text_from_docx(file_path)
        else:
            continue
        texts.append(preprocess(text))
        names.append(os.path.basename(file_path))
    return names, texts

def screen_resumes(job_description, resume_folder):
    job_desc_clean = preprocess(job_description)
    filenames, resume_texts = load_resumes(resume_folder)

    job_emb = model.encode(job_desc_clean, convert_to_tensor=True)
    resume_embs = model.encode(resume_texts, convert_to_tensor=True)

    scores = util.cos_sim(job_emb, resume_embs)[0].cpu().numpy()
    ranked = sorted(zip(filenames, scores), key=lambda x: x[1], reverse=True)

    return ranked
