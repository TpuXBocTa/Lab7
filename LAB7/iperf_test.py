from . import parser


class TestSuite:
    def test_iperf3_client_connection(self, client):
        output, error = client
        assert not error.strip(), f"Client error: {error}"
        intervals = parser.parser(output)
        assert len(intervals) >= 10, "Not enough intervals"
        for value in intervals:
            print(value)
            assert value["Transfer"] > 2, f"Transfer = {value['Transfer']} MBytes"
            assert value["Bitrate"] > 20, f"Bitrate = {value['Bitrate']} Mbits/sec"
