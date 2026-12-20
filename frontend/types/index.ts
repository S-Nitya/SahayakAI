export type Doc = { id: string; name: string; pages: number; created: string };
export type Ref = {
  document_id: string;
  page: number;
  quote: string;
  name: string;
};
export type Answer = { mode: string; answer: string; citations: Ref[] };
export type Message = Answer & {
  id: string;
  question: string;
  helpful?: number | null;
  conversation_id: string;
};
export type Chat = {
  id: string;
  title: string;
  documents: string[];
  messages: Message[];
};
