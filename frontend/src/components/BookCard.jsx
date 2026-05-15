import { BookOpen } from 'lucide-react';

const BookCard = ({ book, onBorrow }) => {
  return (
    <div className="bg-white overflow-hidden shadow rounded-lg border">
      <div className="p-5">
        <div className="flex items-center">
          <div className="flex-shrink-0">
            <BookOpen className="h-6 w-6 text-gray-400" />
          </div>
          <div className="ml-5 w-0 flex-1">
            <dl>
              <dt className="text-sm font-medium text-gray-500 truncate">{book.author}</dt>
              <dd>
                <div className="text-lg font-medium text-gray-900">{book.title}</div>
              </dd>
            </dl>
          </div>
        </div>
      </div>
      <div className="bg-gray-50 px-5 py-3 flex justify-between items-center">
        <div className="text-sm">
          <span className="font-medium text-gray-900">{book.available_copies}</span>
          <span className="text-gray-500 ml-1">copies available</span>
        </div>
        <button
          onClick={() => onBorrow(book.id)}
          disabled={book.available_copies <= 0}
          className={`inline-flex items-center px-3 py-1 border border-transparent text-sm font-medium rounded-md shadow-sm text-white ${
            book.available_copies > 0 ? 'bg-blue-600 hover:bg-blue-700' : 'bg-gray-400 cursor-not-allowed'
          }`}
        >
          Borrow
        </button>
      </div>
    </div>
  );
};

export default BookCard;
