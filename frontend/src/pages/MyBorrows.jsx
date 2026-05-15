import { useState, useEffect } from 'react';
import api from '../api/axios';
import { Calendar, AlertCircle } from 'lucide-react';

export default function MyBorrows() {
  const [borrows, setBorrows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');

  const fetchBorrows = async () => {
    try {
      setLoading(true);
      const response = await api.get('/my-borrows/');
      setBorrows(response.data.results || response.data);
    } catch (err) {
      console.error('Failed to fetch borrows', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBorrows();
  }, []);

  const handleReturn = async (bookId) => {
    try {
      await api.post(`/return/${bookId}/`);
      setMessage('Book returned successfully!');
      fetchBorrows();
      setTimeout(() => setMessage(''), 3000);
    } catch (err) {
      setMessage('Failed to return book');
      setTimeout(() => setMessage(''), 5000);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">My Borrowed Books</h1>

      {message && (
        <div className="p-4 rounded-md bg-green-50 text-green-700">
          {message}
        </div>
      )}

      {loading ? (
        <div className="text-center py-10">Loading your borrows...</div>
      ) : (
        <div className="bg-white shadow overflow-hidden sm:rounded-md border">
          <ul className="divide-y divide-gray-200">
            {borrows.length > 0 ? (
              borrows.map((borrow) => (
                <li key={borrow.id}>
                  <div className="px-4 py-4 flex items-center justify-between sm:px-6">
                    <div className="flex flex-col">
                      <p className="text-sm font-medium text-blue-600 truncate">{borrow.book_title}</p>
                      <div className="mt-2 flex">
                        <div className="flex items-center text-sm text-gray-500">
                          <Calendar className="flex-shrink-0 mr-1.5 h-4 w-4 text-gray-400" />
                          <p>Borrowed on {new Date(borrow.borrow_date).toLocaleDateString()}</p>
                        </div>
                        <div className="ml-6 flex items-center text-sm text-gray-500">
                          <AlertCircle className={`flex-shrink-0 mr-1.5 h-4 w-4 ${borrow.is_returned ? 'text-green-400' : 'text-red-400'}`} />
                          <p>{borrow.is_returned ? 'Returned' : `Due on ${new Date(borrow.due_date).toLocaleDateString()}`}</p>
                        </div>
                      </div>
                    </div>
                    {!borrow.is_returned && (
                      <button
                        onClick={() => handleReturn(borrow.book)}
                        className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-green-600 hover:bg-green-700"
                      >
                        Return
                      </button>
                    )}
                  </div>
                </li>
              ))
            ) : (
              <li className="px-4 py-10 text-center text-gray-500 sm:px-6">You haven't borrowed any books yet.</li>
            )}
          </ul>
        </div>
      )}
    </div>
  );
}
