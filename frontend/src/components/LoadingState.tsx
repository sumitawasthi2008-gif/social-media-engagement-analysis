import { Loader2 } from 'lucide-react';

export function LoadingState({ message = 'Loading engagement analytics...' }: { message?: string }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-slate-200 bg-white py-16 text-center shadow-sm">
      <Loader2 className="h-8 w-8 animate-spin text-navy-700" />
      <p className="mt-3 text-sm font-medium text-slate-600">{message}</p>
    </div>
  );
}
