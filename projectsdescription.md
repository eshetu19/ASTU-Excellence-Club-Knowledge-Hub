# what is the project idea in a simple language

- building Rag system that has the following documents 
  . club information :- mission , vision, history, structure, rules ,divisions  
  . club joining information : acceptance criteria, benefits and resposibility 
  . division information : the vision and mission of each club divisions , how to join those clubs ,rules in that division what are the benefits and responsibilities of students joining those divisions
  . the resources : roadmaps, learning resources for each divisions

these documents are uploaded by the club admins so the club admin should be authenticated email and password

here there is no complicated things just the admin fills the meta data of the file then simply upload it but if the file is unrelated to the above things the agent should suggest the admin to review the file and the system should  provide the admins a means to edit and re upload the file .




- then the RAG pipeline works on this document simple by 
  . ingestion
  . retrieval
  . generation
  . evaluation
  .one central file orchestrate the entire pipeline

- here I don't need unecessary sophistacted things such public, private,uproved, un uproved , 
- I use the LLAMA index only no need for hybrid implementation

# the server side 
- I should write the admin authentication simple authentication no need for complicate library
- we dont do anything with document approval here same in the Ai engine
- so we will avoid these things from every server and ai_engine files
    visibility: str
    verification_status: str
    approved_for_public: bool

the other things remain
# we will improve the problems why gemini says overloaded by thinking on the RAG process 




