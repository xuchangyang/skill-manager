import { type FC, type ReactNode } from 'react';

export const Spinner: FC<{ className?: string }> = ({ className = '' }) => (
  <div className={`flex items-center justify-center p-8 ${className}`}>
    <div className="h-6 w-6 animate-spin rounded-full border-2 border-gray-300 border-t-blue-500" />
  </div>
);

export const EmptyState: FC<{ icon?: string; title: string; description?: string }> = ({
  icon = '📭',
  title,
  description,
}) => (
  <div className="flex flex-col items-center justify-center py-16 text-center">
    <span className="text-4xl">{icon}</span>
    <h3 className="mt-3 text-lg font-medium text-gray-500">{title}</h3>
    {description && <p className="mt-1 text-sm text-gray-400">{description}</p>}
  </div>
);

export const ErrorBoundaryFallback: FC<{ error?: string; onRetry?: () => void }> = ({
  error,
  onRetry,
}) => (
  <div className="flex flex-col items-center justify-center py-16 text-center">
    <span className="text-4xl">💥</span>
    <h3 className="mt-3 text-lg font-medium text-red-500">Something went wrong</h3>
    {error && <p className="mt-1 max-w-md text-sm text-gray-400">{error}</p>}
    {onRetry && (
      <button
        onClick={onRetry}
        className="mt-4 rounded-lg bg-blue-500 px-4 py-2 text-sm text-white hover:bg-blue-600"
      >
        Retry
      </button>
    )}
  </div>
);

export const Badge: FC<{
  children: ReactNode;
  color?: string;
  className?: string;
  onClick?: () => void;
}> = ({ children, color, className = '', onClick }) => {
  const bg = color ? { backgroundColor: color + '22', color: color } : {};
  return (
    <span
      className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ${onClick ? 'cursor-pointer hover:opacity-80' : ''} ${className}`}
      style={bg}
      onClick={onClick}
    >
      {children}
    </span>
  );
};

export const Modal: FC<{
  open: boolean;
  onClose: () => void;
  children: ReactNode;
  title?: string;
}> = ({ open, onClose, children, title }) => {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      <div className="absolute inset-0 bg-black/40" onClick={onClose} />
      <div className="relative z-10 w-full max-w-lg rounded-xl bg-white p-6 shadow-xl dark:bg-gray-800">
        {title && (
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-semibold">{title}</h2>
            <button onClick={onClose} className="text-gray-400 hover:text-gray-600">&times;</button>
          </div>
        )}
        {children}
      </div>
    </div>
  );
};
