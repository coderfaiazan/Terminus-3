# frozen_string_literal: true

def archive_list(view)
  Array(view).map { |r| r["row_id"] || r["id"] }
end
