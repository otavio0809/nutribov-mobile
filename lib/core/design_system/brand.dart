import 'package:flutter/material.dart';

const ruralFacilName = 'Rural Fácil';

class RuralFacilMark extends StatelessWidget {
  const RuralFacilMark({super.key, this.size = 36});
  final double size;

  @override
  Widget build(BuildContext context) => SizedBox.square(
    dimension: size,
    child: ClipRRect(
      borderRadius: BorderRadius.circular(6),
      child: FittedBox(
        child: SizedBox(
          width: 34,
          height: 30,
          child: Stack(children: [
            Positioned(
              left: -154,
              top: -14,
              width: 251,
              height: 251,
              child: Image.asset('assets/rural-facil-identidade.jpeg'),
            ),
          ]),
        ),
      ),
    ),
  );
}
