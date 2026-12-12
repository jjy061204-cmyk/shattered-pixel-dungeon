/*
 * Mirror Pixel Dungeon 모드: 어나더 마스터 전용 비단 UI
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.ui;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.watabou.noosa.Group;
import com.watabou.noosa.Image;
import com.watabou.noosa.SkinnedBlock;

//마스터의 인벤토리·뽑기 창: 붉은 비단(마름모 무늬·금실 꽃)을 깔고 두 모서리에 금실 모란 수놓기
//틀은 Chrome.Type.MASTER_* (interfaces/master_ui.png), 바탕 무늬는 interfaces/master_silk.png
public class MasterSilk extends Group {

	public static boolean on(){
		return Gacha.master();
	}

	private final SkinnedBlock cloth;
	private final Image cornerTL, cornerBR;

	public MasterSilk( float w, float h ){
		super();
		cloth = new SkinnedBlock( Math.max( 1, w ), Math.max( 1, h ), Assets.Interfaces.MASTER_SILK );
		add( cloth );
		cornerTL = new Image( Assets.Interfaces.MASTER_UI, 0, 24, 16, 16 );
		add( cornerTL );
		cornerBR = new Image( Assets.Interfaces.MASTER_UI, 16, 24, 16, 16 );
		add( cornerBR );
		place( 0, 0, w, h );
	}

	public void alpha( float a ){
		cloth.alpha( a );
		cornerTL.alpha( a );
		cornerBR.alpha( a );
	}

	public void place( float x, float y, float w, float h ){
		cloth.x = x;
		cloth.y = y;
		cloth.size( Math.max( 1, w ), Math.max( 1, h ) );
		boolean room = w >= 40 && h >= 40;
		cornerTL.visible = cornerBR.visible = room;
		cornerTL.x = x;
		cornerTL.y = y;
		cornerBR.x = x + w - 16;
		cornerBR.y = y + h - 16;
	}
}
