/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마도사의 마법 창 (12-25): 성서·성배 창처럼 — 누르면 쓰고, 길게 누르면 행동 버튼이나 퀵슬롯에 등록, i로 설명.
 * 대마법사는 새겨 둔 마법을 한눈에 펼쳐 보고, 다른 마법으로 바꿔 새기는 화면이 따로 있음 (12-29)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.SPDSettings;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageGrand;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School;
import com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome;
import com.shatteredpixel.shatteredpixeldungeon.items.SkillSlot;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.ui.IconButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.ColorBlock;
import com.watabou.utils.DeviceCompat;

import java.util.ArrayList;

public class WndMageSpells extends Window {

	//쓰기 · 설명 보기 · 퀵슬롯에 넣을 것 고르기 · 바꿔 새기기 (대마법사)
	public static final int USE = 0, INFO = 1, PICK = 2, EDIT = 3;

	private static final int BTN = 20;

	private final ArcaneTome tome;
	private final Hero hero;
	private final Mana mana;
	private final int mode, slot;

	//가로 화면에서는 넓게 펴서 학파 마법 여덟을 한 줄에 (세로는 네 개씩 두 줄)
	private final boolean wide = PixelScene.landscape();
	//대마법사가 새겨 둔 마법을 한눈에 보는 화면: 숫자를 아이콘 안에 넣어 촘촘하게
	private final boolean dense;
	private final int WIDTH;

	public WndMageSpells( ArcaneTome tome, Hero hero, boolean info ){ this( tome, hero, info ? INFO : USE, -1 ); }

	//slot: 고르기 모드에서 넣을 퀵슬롯 칸
	public WndMageSpells( ArcaneTome tome, Hero hero, int mode, int slot ){
		super();
		this.tome = tome;
		this.hero = hero;
		this.mode = mode;
		this.slot = slot;
		mana = Mana.of( hero );
		School school = School.of( hero );
		dense = school == School.GRAND && mode != EDIT;
		WIDTH = wide ? dense ? 230 : 208 : 120;
		chrome.hardlight( 0xB4CCF0 );

		IconTitle title = new IconTitle( mode == INFO ? Icons.INFO.get() : book(), Messages.titleCase( Messages.get( this, mode == INFO ? "info_title" : mode == PICK ? "pick_title" : mode == EDIT ? "edit_title" : "use_title" ) ) );
		title.setRect( 0, 0, WIDTH - 18, 0 );
		title.color( 0x9CD8FF );
		add( title );

		if (mode != PICK){
			//쓰기와 설명 보기를 오감. 바꿔 새기기에서는 돌아가기
			IconButton btnInfo = new IconButton( mode == USE ? Icons.INFO.get() : book() ){
				@Override
				protected void onClick(){ turn( WndMageSpells.this.mode == USE ? INFO : USE ); }
			};
			btnInfo.setRect( WIDTH - 16, 0, 16, 16 );
			add( btnInfo );
		}

		boolean bare = ArcaneTome.equipped( hero ) == null && mode != EDIT;
		String key = mode == PICK ? "pick_desc" : mode == EDIT ? "edit_desc" : mode == INFO ? "info_desc" : DeviceCompat.isDesktop() ? "use_desc_desktop" : "use_desc_mobile";
		RenderedTextBlock msg = PixelScene.renderTextBlock( bare ? Messages.get( this, "bare", Math.round( 100 * (1f - MageCast.BARE_MULT) ) ) : Messages.get( this, key ), 6 );
		msg.maxWidth( WIDTH );
		if (bare) msg.hardlight( 0xFFC070 );
		msg.setPos( 0, title.bottom() + 4 );
		add( msg );
		float y = msg.bottom() + 4;

		if (mode != EDIT) y = gauge( y );

		if (mode == EDIT){
			y = tabs( y );
			y = school( mana.tab(), y );
		} else if (school == School.GRAND){
			y = grid( MageSpell.colorless( hero ), Messages.get( this, "colorless_grand" ), 0x9CD8FF, y );
			y = grid( MageGrand.engraved( hero, false ), Messages.get( this, "low" ), 0xFFE6B0, y );
			y = grid( MageGrand.engraved( hero, true ), Messages.get( this, "high" ), 0xFFE6B0, y );
			if (mode != PICK){
				RedButton edit = new RedButton( Messages.get( this, "edit" ), 7 ){
					@Override
					protected void onClick(){ turn( EDIT ); }
				};
				edit.setRect( 0, y, WIDTH, 16 );
				add( edit );
				y = edit.bottom();
			}
		} else {
			ArrayList<MageSpell> free = MageSpell.colorless( hero );
			if (wide) y = row( free, Messages.get( this, "colorless" ), 0x9CD8FF, y );
			else {
				//세로로 긴 화면에서는 네 개씩
				y = row( new ArrayList<>( free.subList( 0, Math.min( 4, free.size() ) ) ), Messages.get( this, "colorless" ), 0x9CD8FF, y );
				if (free.size() > 4) y = row( new ArrayList<>( free.subList( 4, free.size() ) ), null, 0, y + 2 );
			}
			if (school != null) y = school( school, y + 4 );
			else {
				RenderedTextBlock none = PixelScene.renderTextBlock( Messages.get( this, "no_school" ), 6 );
				none.maxWidth( WIDTH );
				none.hardlight( 0x8898B0 );
				none.setPos( 0, y + 4 );
				add( none );
				y = none.bottom();
			}
		}
		resize( WIDTH, (int) Math.ceil( y ) );

		if (SPDSettings.interfaceSize() != 2) offset( 0, (int) Math.max( -20, GameScene.uiCamera.height / 2 - 30 - height / 2 ) );
	}

	private void turn( int to ){
		hide();
		GameScene.show( new WndMageSpells( tome, hero, to, slot ) );
	}

	private ItemSprite book(){
		return tome == null ? new ItemSprite( ItemSpriteSheet.ARCANE_TOME ) : new ItemSprite( tome );
	}

	//마나: 파란 막대
	private float gauge( float y ){
		block( 0, y, WIDTH, 11, 0xFF060A18 );
		block( 1, y + 1, WIDTH - 2, 9, 0xFF101C40 );
		int fill = Math.round( (WIDTH - 2) * Math.min( 1f, mana.current() / (float) Math.max( 1, mana.max() ) ) );
		if (fill > 0){
			block( 1, y + 1, fill, 9, 0xFF2C62B8 );
			block( 1, y + 1, fill, 2, 0xFF62AEEC );
			block( 1, y + 8, fill, 2, 0xFF1C4080 );
		}
		RenderedTextBlock left = PixelScene.renderTextBlock( Messages.get( this, "mana", mana.current(), mana.max() ), 6 );
		left.hardlight( 0xE8F4FF );
		left.setPos( (WIDTH - left.width()) / 2f, y + (11 - left.height()) / 2f + 0.5f );
		PixelScene.align( left );
		add( left );
		return y + 15;
	}

	//학파 하나의 기본 넷과 상급 넷
	private float school( School school, float y ){
		ArrayList<MageSpell> low = MageSpell.ofSchool( school, false ), high = MageSpell.ofSchool( school, true );
		if (wide){
			low.addAll( high );
			return row( low, school.sub.title(), school.color, y );
		}
		y = row( low, school.sub.title(), school.color, y );
		return row( high, null, 0, y + 3 );
	}

	//가운데에 이름, 양옆에 가는 줄
	private float head( String name, int color, float y ){
		RenderedTextBlock head = PixelScene.renderTextBlock( name, 6 );
		head.hardlight( color );
		head.setPos( (WIDTH - head.width()) / 2f, y );
		PixelScene.align( head );
		add( head );
		float side = (WIDTH - head.width()) / 2f - 4, ly = y + head.height() / 2f;
		if (side > 2){
			block( 0, ly, side, 1, 0xFF34507C );
			block( WIDTH - side, ly, side, 1, 0xFF34507C );
		}
		return head.bottom() + 3;
	}

	private float row( ArrayList<MageSpell> spells, String name, int color, float y ){
		float top = name != null ? head( name, color, y ) : y + 1;
		float space = Math.min( 6, (WIDTH - spells.size() * BTN) / (float) Math.max( 1, spells.size() - 1 ) ), x = (WIDTH - spells.size() * (BTN + space) + space) / 2f;
		for (MageSpell s : spells){
			SpellButton b = new SpellButton( s );
			b.setRect( x, top, BTN, BTN );
			add( b );
			x += BTN + space;
		}
		return top + BTN + 9;
	}

	//촘촘한 줄: 한 줄에 여섯(가로 화면은 열하나), 덜 찬 줄은 가운데로
	private float grid( ArrayList<MageSpell> spells, String name, int color, float y ){
		y = head( name, color, y );
		int cols = wide ? 11 : 6;
		float step = wide ? 21 : 20;
		for (int i = 0; i < spells.size(); i++){
			int line = i / cols, many = Math.min( cols, spells.size() - line * cols );
			SpellButton b = new SpellButton( spells.get( i ) );
			b.setRect( (WIDTH - many * step + step - BTN) / 2f + i % cols * step, y + line * 21, BTN, BTN );
			add( b );
		}
		return y + (spells.size() + cols - 1) / cols * 21 + 2;
	}

	private void block( float x, float y, float w, float h, int color ){
		ColorBlock b = new ColorBlock( w, h, color );
		b.x = x;
		b.y = y;
		add( b );
	}

	// ───── 바꿔 새기기 (대마법사) ─────

	private float tabs( float y ){
		School[] all = School.elements();
		int cols = wide ? 11 : 6, last = all.length % cols;
		float gap = wide ? 1 : 2, w = (int) ((WIDTH - gap * (cols - 1)) / cols), left = (int) ((WIDTH - w * cols - gap * (cols - 1)) / 2);
		for (int i = 0; i < all.length; i++){
			//덜 찬 마지막 줄은 가운데로
			float x = left + i % cols * (w + gap) + (last > 0 && i / cols == all.length / cols ? (cols - last) * (w + gap) / 2f : 0), top = y + i / cols * (18 + gap);
			final School s = all[i];
			Tab t = new Tab( s ){
				@Override
				protected void onClick(){
					if (mana.tab() == s) return;
					mana.setTab( s );
					turn( EDIT );
				}
			};
			t.setRect( x, top, w, 18 );
			add( t );
		}
		return y + (all.length + cols - 1) / cols * (18 + gap) + 3;
	}

	//학파 하나를 고르는 칸: 지금 보는 학파는 그 빛깔로 밝음
	private class Tab extends Button {
		private final ColorBlock edge, body;
		private final HeroIcon icon;
		private final School school;

		Tab( School s ){
			school = s;
			boolean now = mana.tab() == s;
			edge = new ColorBlock( 1, 1, now ? 0xFF000000 | s.color : 0xFF24386C );
			body = new ColorBlock( 1, 1, now ? 0xFF203868 : 0xFF0C1430 );
			icon = new HeroIcon( s.sub );
			if (!now) icon.alpha( 0.6f );
			add( edge ); add( body ); add( icon );
		}

		@Override
		protected void layout(){
			super.layout();
			if (icon == null) return;
			edge.size( width, height );         edge.x = x;     edge.y = y;
			body.size( width - 2, height - 2 ); body.x = x + 1; body.y = y + 1;
			icon.x = x + (width - icon.width()) / 2f;
			icon.y = y + (height - icon.height()) / 2f;
			PixelScene.align( icon );
		}

		@Override
		protected String hoverText(){ return Messages.titleCase( school.sub.title() ); }
	}

	//설명을 보여 주고, 새길지 물음
	private void askEngrave( final MageSpell s ){
		final boolean now = MageGrand.engraved( hero, s );
		String why = now ? "engraved_now" : MageGrand.cantEngrave( hero, s );
		String d = s.desc( hero, MageCast.lvl( hero ) ) + "\n\n" + Messages.get( this, "cost", s.cost( hero ) );
		if (!s.reached( hero )) d += "\n\n" + need( s );
		else if (why != null) d += "\n\n_" + Messages.get( this, why ) + "_";
		if (why != null){
			GameScene.show( new WndTitledMessage( s.icon( true ), Messages.titleCase( s.title() ), d ) );
			return;
		}
		MageSpell old = MageGrand.engraved( hero, s.school, s.advanced() );
		d += "\n\n" + Messages.get( this, "engrave_ask", old == null ? "" : old.title(), MageGrand.ENGRAVE_TURNS );
		GameScene.show( new WndOptions( s.icon( true ), Messages.titleCase( s.title() ), d, Messages.get( this, "engrave_yes" ), Messages.get( this, "engrave_no" ) ){
			@Override
			protected void onSelect( int index ){
				if (index != 0) return;
				WndMageSpells.this.hide();
				MageGrand.engrave( hero, s );
			}
		} );
	}

	private String need( MageSpell s ){
		return s.advanced() ? Messages.get( this, "learn_boss", s.needBosses(), Mana.bosses( hero ) ) : Messages.get( this, "learn_at", s.learnLevel() );
	}

	private class SpellButton extends IconButton {

		private final MageSpell spell;
		private final boolean known;
		private ColorBlock frame, inner, shine;
		private BitmapText cost;

		SpellButton( MageSpell spell ){
			super( spell.icon( true ) );
			this.spell = spell;
			boolean gold = mode == EDIT ? MageGrand.engraved( hero, spell ) : mana.quick() == spell;
			known = mode == EDIT ? spell.reached( hero ) : spell.learned( hero );
			//퀵슬롯에 넣어 둔 마법은 하늘빛 테두리
			boolean slotted = !gold && mode != EDIT && SkillSlot.find( spell ) != -1;
			frame = new ColorBlock( 1, 1, gold ? 0xFFE0B040 : slotted ? 0xFF6CC8FF : 0xFF34507C );
			inner = new ColorBlock( 1, 1, 0xFF0C1430 );
			shine = new ColorBlock( 1, 1, gold ? 0xFF8A6A30 : 0xFF24386C );
			addToBack( shine );
			addToBack( inner );
			addToBack( frame );
			cost = new BitmapText( PixelScene.pixelFont );
			if (!known) cost.text( spell.advanced() ? "boss" : "lv" + spell.learnLevel() );
			else if (spell == MageSpell.BLINK && mana.blinkCd > 0) cost.text( mana.blinkCd + "t" );
			else cost.text( Integer.toString( spell.cost( hero ) ) );
			cost.measure();
			cost.hardlight( !known ? 0x8890A0 : gold ? 0xFFFF44 : 0x9CD8FF );
			add( cost );
			dim();
		}

		private void dim(){
			boolean bright = mode == USE ? MageCast.canUse( hero, spell ) : mode == EDIT ? MageGrand.engraved( hero, spell ) : known;
			icon.alpha( bright ? 1f : mode == EDIT && known ? 0.6f : 0.35f );
		}

		@Override
		protected void onPointerUp(){
			super.onPointerUp();
			dim();
		}

		@Override
		protected void layout(){
			super.layout();
			if (frame == null) return;
			int edge = dense ? 0 : 1;
			frame.size( width + 2 * edge, height + 2 * edge ); frame.x = x - edge; frame.y = y - edge;
			inner.size( width, height );         inner.x = x;     inner.y = y;
			shine.size( width, 1 );              shine.x = x;     shine.y = y;
			if (dense){
				//숫자는 아이콘 안 오른쪽 아래에
				cost.x = x + width - cost.width();
				cost.y = y + height - cost.baseLine() - 1;
			} else {
				cost.x = x + (width - cost.width()) / 2f;
				cost.y = y + height + 1;
			}
			PixelScene.align( cost );
		}

		private void showInfo(){
			String d = spell.desc( hero, MageCast.lvl( hero ) ) + "\n\n" + Messages.get( WndMageSpells.class, "cost", spell.cost( hero ) );
			if (!known) d += "\n\n" + need( spell );
			GameScene.show( new WndTitledMessage( spell.icon( true ), Messages.titleCase( spell.title() ), d ) );
		}

		@Override
		protected void onClick(){
			if (mode == EDIT) askEngrave( spell );
			else if (mode == INFO || !known) showInfo();
			else {
				hide();
				if (mode == PICK) SkillSlot.put( slot, new SkillSlot( spell ) );
				else MageCast.use( hero, spell );
			}
		}

		//길게 누르거나 오른쪽 단추: 행동 버튼이나 퀵슬롯에 등록
		@Override
		protected boolean onLongClick(){
			if (mode == EDIT || !known) return false;
			hide();
			if (mode == PICK) SkillSlot.put( slot, new SkillSlot( spell ) );
			else GameScene.show( new WndSkillSlots( new SkillSlot( spell ) ) );
			return true;
		}

		@Override
		protected void onRightClick(){ onLongClick(); }

		@Override
		protected String hoverText(){
			return "_" + Messages.titleCase( spell.title() ) + "_";
		}
	}
}
