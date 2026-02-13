import React from 'react';

const TableView = ({ tableData }) => {
  if (!tableData || !tableData.headers || !tableData.rows) {
    return null;
  }

  return (
    <div className="my-2 w-full overflow-hidden">
      {tableData.explanation && (
        <p className="mb-2 text-sm text-gray-700">{tableData.explanation}</p>
      )}

      <div className="overflow-x-auto" style={{ maxWidth: '100%', width: '100%' }}>
        <table className="divide-y divide-gray-200 bg-white dark:divide-gray-700 dark:bg-gray-800">
          <thead className="bg-gray-50 dark:bg-gray-700">
            <tr>
              {tableData.headers.map((header, index) => (
                <th
                  key={index}
                  scope="col"
                  className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider dark:text-gray-300 whitespace-nowrap"
                >
                  {header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
            {tableData.rows.map((row, rowIndex) => (
              <tr key={rowIndex} className="hover:bg-gray-50 dark:hover:bg-gray-600">
                {row.map((cell, cellIndex) => (
                  <td
                    key={cellIndex}
                    className="px-6 py-4 text-sm text-gray-800 dark:text-gray-200 whitespace-nowrap"
                  >
                    {cell}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {tableData.notes && (
        <p className="mt-2 text-xs text-gray-500 dark:text-gray-400">{tableData.notes}</p>
      )}
    </div>
  );
};

export default TableView;