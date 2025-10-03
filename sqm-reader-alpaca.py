# SQM reader implemented using python-alpaca-server

from typing import List
import serial
import time
import random
from python_alpaca_server.app import AlpacaServer, Description
from python_alpaca_server.devices.observingconditions import ObservingConditions
from python_alpaca_server.errors import NotImplementedError
from python_alpaca_server.request import ActionRequest, CommandRequest, CommonRequest, PutConnectedRequest, SensorNameRequest, PutAveragePeriodRequest
from python_alpaca_server.device import DeviceType

# Make this configurable
USB_PORT = '/dev/ttyUSB0'

# Inherit from the base SafetyMonitor class, and implement the methods.
class SQMReader(ObservingConditions):
    def __init__(self, unique_id: str):
        super().__init__(unique_id)
        self._connected = False
        self._serial = None
        self._port = USB_PORT
        self._last_reading = None
        self._last_update_time = 0
        self._fake = False  #
        self.device_type = DeviceType.ObservingConditions

    def _send_cmd(self, cmd: str) -> str:
        if not self._connected:
            raise NotImplementedError("Device not connected")

        encoded = (cmd + '\n').encode()
        self._serial.write(encoded)
        time.sleep(1)
        out = ''
        while self._serial.inWaiting() > 0:
            out += self._serial.read(1).decode('utf-8')
        return out.strip()

    def _sqm_read_parse(self, txt: str) -> tuple:
        """Parse SQM response into magnitude and temperature.
        Example input: 00.00m,0000557221Hz,0000000000c,0000000.000s, 037.0C
        Returns: (magnitude, temperature)"""
        offset = 1

        entities = txt.strip().split(",")
        mag = float(entities[0+offset][:-1])  # get rid of the m suffix
        temp = float(entities[4+offset].strip()[:-1])  # get rid of the C suffix
        return (mag, temp)

    def _refresh_reading(self):
        """Read fresh data from the device"""
        if not self._connected:
            raise NotImplementedError("Device not connected")

        if not self._fake:
            rx_response = self._send_cmd("rx")
            self._last_reading = self._sqm_read_parse(rx_response)
        else:
            self._last_reading = (21.0 + random.random() * 1.0, 20.0 + random.random() * 1.0)

        self._last_update_time = time.time()

    def get_averageperiod(self, req: CommonRequest) -> float:
        return 0.0  # Default value for average period

    def put_averageperiod(self, req: PutAveragePeriodRequest) -> None:
        pass  # Ignore average period changes

    def get_cloudcover(self, req: CommonRequest) -> float:
        return 0.0  # No cloud cover data available

    def get_dewpoint(self, req: CommonRequest) -> float:
        return 0.0  # No dew point data available

    def get_humidity(self, req: CommonRequest) -> float:
        return 0.0  # No humidity data available

    def get_pressure(self, req: CommonRequest) -> float:
        return 0.0  # No pressure data available

    def get_rainrate(self, req: CommonRequest) -> float:
        return 0.0  # No rain rate data available

    def get_skybrightness(self, req: CommonRequest) -> float:
        if not self._connected:
            return 0.0
        if self._last_reading is None or time.time() - self._last_update_time > 60:
            self._refresh_reading()
        return self._last_reading[0]  # Sky brightness is the same as sky quality for SQM

    def get_skyquality(self, req: CommonRequest) -> float:
        if not self._connected:
            return 0.0
        if self._last_reading is None or time.time() - self._last_update_time > 60:
            self._refresh_reading()
        return self._last_reading[0]

    def get_skytemperature(self, req: CommonRequest) -> float:
        return 0.0  # No sky temperature data available

    def get_starfwhm(self, req: CommonRequest) -> float:
        return 0.0  # No star FWHM data available

    def get_temperature(self, req: CommonRequest) -> float:
        if not self._connected:
            return 0.0
        if self._last_reading is None or time.time() - self._last_update_time > 60:
            self._refresh_reading()
        return self._last_reading[1]

    def get_winddirection(self, req: CommonRequest) -> float:
        return 0.0  # No wind direction data available

    def get_windgust(self, req: CommonRequest) -> float:
        return 0.0  # No wind gust data available

    def get_windspeed(self, req: CommonRequest) -> float:
        return 0.0  # No wind speed data available

    def put_refresh(self, req: CommonRequest) -> None:
        if self._connected:
            self._refresh_reading()

    def get_sensordescription(self, req: SensorNameRequest) -> str:
        return "Unihedron SQM-LU reader"

    def get_timesincelastupdate(self, req: SensorNameRequest) -> float:
        if self._last_update_time == 0:
            return 0.0
        return time.time() - self._last_update_time


    def put_action(self, req: ActionRequest) -> str:
        raise NotImplementedError(req)

    def put_command_blind(self, req: CommandRequest) -> None:
        raise NotImplementedError(req)

    def put_command_bool(self, req: CommandRequest) -> bool:
        raise NotImplementedError(req)

    def put_command_string(self, req: CommandRequest) -> str:
        raise NotImplementedError(req)

    def get_connected(self, req: CommonRequest) -> bool:
        return self._connected

    def put_connected(self, req: PutConnectedRequest) -> None:
        if req.Connected and not self._connected:
            if not self._fake:
                self._serial = serial.Serial(
                    port=self._port,
                    baudrate=115200,
                    parity=serial.PARITY_NONE,
                    stopbits=serial.STOPBITS_ONE,
                    bytesize=serial.EIGHTBITS
                )
            self._connected = True
        elif not req.Connected and self._connected:
            if not self._fake:
                self._serial.close()
                self._serial = None
            self._connected = False

    def get_description(self, req: CommonRequest) -> str:
        return "Unihedron SQM-LU monitor driver by Borowka Observatory"

    def get_driverinfo(self, req: CommonRequest) -> str:
        return "Experimental driver for SQM-LU"

    def get_driverversion(self, req: CommonRequest) -> str:
        return "0.1.0"

    def get_interfaceversion(self, req: CommonRequest) -> int:
        return 1

    def get_name(self, req: CommonRequest) -> str:
         return "Unihedron SQM monitor"

    def get_supportedactions(self, req: CommonRequest) -> List[str]:
        return []

    # def get_issafe(self, req: CommonRequest) -> bool:
    #     if not self._connected:
    #         return False

    #     # TODO: Check something to see if we are safe to observe. Return True if safe.
    #     return False


def get_server_description() -> Description:
    return Description(
        ServerName="Unihedron SQM Reader",
        Manufacturer="Borowka Observatory",
        ManufacturerVersion="0.1.0",
        Location="MyLocation",
    )


if __name__ == "__main__":
    import uvicorn
    from python_alpaca_server.api.observingconditions import create_router as create_observingconditions_router

    port = 11111

    # Create the SQM reader with device number 0
    sqm_reader = SQMReader("unihedron-sqm-lu")
    sqm_reader.device_number = 0  # Explicitly set device number to 0

    # Create the server with the device
    svr = AlpacaServer(get_server_description, [sqm_reader])

    # Create a FastAPI application we can attach to uvicorn or any other WSGI server.
    app = svr.create_app(port)

    # Add the observing conditions router
    app.include_router(
        create_observingconditions_router([sqm_reader]),
        prefix="/api/v1",
    )

    try:
        uvicorn.run(app, host="0.0.0.0", port=port)
    except KeyboardInterrupt:
        pass
