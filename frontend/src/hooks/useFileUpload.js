import { useState } from 'react';
import { FileService } from '../services/fileService';
import { v4 as uuidv4 } from 'uuid';

export const useFileUpload = () => {
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);

  const createMessage = (content, isError = false) => ({
    id: uuidv4(),
    type: 'system',
    content,
    timestamp: new Date().toLocaleTimeString(),
    ...(isError && { isError: true })
  });

  const uploadFiles = async (files) => {
    setUploading(true);
    setUploadError(null);
    
    try {
      const result = await FileService.uploadFiles(files);
      const message = createMessage(
        `Successfully uploaded ${files.length} file(s): ${files.map(f => f.name).join(', ')}. Total chunks processed: ${result.total_chunks}`
      );
      return { success: true, message, result };
    } catch (error) {
      const errorMessage = createMessage(`Upload failed: ${error.message}`, true);
      setUploadError(error);
      return { success: false, message: errorMessage, error };
    } finally {
      setUploading(false);
    }
  };

  const uploadUrl = async (url) => {
    setUploading(true);
    setUploadError(null);
    
    try {
      const result = await FileService.uploadUrl(url);
      const message = createMessage(
        `Successfully processed URL: ${url}. Content has been indexed.`
      );
      return { success: true, message, result };
    } catch (error) {
      const errorMessage = createMessage(`URL processing failed: ${error.message}`, true);
      setUploadError(error);
      return { success: false, message: errorMessage, error };
    } finally {
      setUploading(false);
    }
  };

  return {
    uploadFiles,
    uploadUrl,
    uploading,
    error: uploadError,
    resetError: () => setUploadError(null)
  };
};
