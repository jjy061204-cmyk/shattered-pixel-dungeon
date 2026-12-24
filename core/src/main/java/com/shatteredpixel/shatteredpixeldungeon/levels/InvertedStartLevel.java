/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 도전 '뒤집힌 던전'의 첫 층 (화면 25층): 요그제바가 떠난 텅 빈 보스방 (12-24, 사용자 기획)
 *  - 방은 원작 25층 그대로. 내려가는 계단은 해골 더미로 막혀 있고, 그 앞에서 시작해 위쪽 계단으로 나감
 *  - 몹·물건·다시 나타나는 몹 없음. 이 층 몫의 물건·경험치는 다음 층(RegularLevel·Level)에 얹음
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.watabou.noosa.audio.Music;

public class InvertedStartLevel extends HallsBossLevel {

	{
		//보스방은 원래 네 칸만 보이지만, 이 도전의 지옥은 어둡지 않음
		viewDistance = Dungeon.isChallenged( Challenges.DARKNESS ) ? 2 : 8;
	}

	@Override
	public void playLevelMusic() {
		Music.INSTANCE.playTracks( HallsLevel.HALLS_TRACK_LIST, HallsLevel.HALLS_TRACK_CHANCES, false );
	}

	//두 계단의 구실을 바꾼 뒤, 내려가는 계단 앞 세 칸을 해골 더미로 막음 (열린 계단 그림은 HallsBossLevel.CenterPiece*)
	@Override
	protected void flipStairs() {
		super.flipStairs();
		for (LevelTransition t : transitions){
			if (t.type != LevelTransition.Type.REGULAR_ENTRANCE) continue;
			int front = t.centerCell + width();
			for (int i = -1; i <= 1; i++) map[front + i] = Terrain.STATUE;
			//누르는 자리는 계단 앞면과 해골 더미, 영웅은 그 두 칸 앞에 섬
			t.top = t.bottom;
			t.bottom++;
			t.centerCell = front + 2*width();
		}
		buildFlagMaps();
	}

	@Override
	protected void createItems() {
		//비어 있음
	}

	//막힌 계단을 누르면 바로 앞의 해골 더미까지 걸어감 (Hero.actTransition)
	public int sealedFront( int cell ){
		LevelTransition t = getTransition( cell );
		if (t == null || t.type != LevelTransition.Type.REGULAR_ENTRANCE) return cell;
		return cell % width() + t.bottom * width();
	}

	public boolean atSealedStairs( int heroPos, int cell ){
		LevelTransition t = getTransition( cell );
		return t != null && t.type == LevelTransition.Type.REGULAR_ENTRANCE && adjacent( heroPos, cell );
	}
}
