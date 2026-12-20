import Link from "next/link";
import { BookOpenCheck } from "lucide-react";
export default function Brand() {
  return (
    <Link
      href="/"
      className="inline-flex items-center gap-2 text-xl font-bold tracking-tight"
    >
      <span className="rounded-xl bg-indigo-600 p-2 text-white">
        <BookOpenCheck size={22} />
      </span>
      <span>
        Sahayak<span className="text-indigo-600">AI</span>
      </span>
    </Link>
  );
}
