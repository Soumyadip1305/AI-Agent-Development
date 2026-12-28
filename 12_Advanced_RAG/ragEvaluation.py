def evaluate_retrieval(results,expected_chunk_id):
    retrieved_id=[result['chunk_id']
                  for result in results]
    return expected_chunk_id in retrieved_id