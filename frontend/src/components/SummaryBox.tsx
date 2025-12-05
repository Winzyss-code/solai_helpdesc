interface Props {
  summary: string;
}

const SummaryBox = ({ summary }: Props) => (
  <div className="bg-white border rounded p-3 shadow-sm">
    <div className="text-sm text-gray-500 mb-1">AI Summary</div>
    <p className="text-gray-800 text-sm">{summary}</p>
  </div>
);

export default SummaryBox;




