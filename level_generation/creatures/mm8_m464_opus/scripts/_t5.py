import face_paint as f; L=f.LID; print(len(L)); print(L[L[:,0].argsort()].round(1).tolist())
